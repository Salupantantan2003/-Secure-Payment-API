"""
Part C: Rate Limiting using django-ratelimit
Part D: Secure Logging of security events
"""
import logging
from django.contrib.auth import authenticate
from django.utils.decorators import method_decorator
from ratelimit.decorators import ratelimit

from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from .models import PaymentRecord, FailedLoginAttempt
from .serializers import PaymentRecordSerializer

# Part D: Security logger (maps to 'payments.security' in LOGGING config)
logger = logging.getLogger('payments.security')


def get_client_ip(request):
    """Extract real IP from request headers."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


# ─── Part C + D: Secure Login View with Rate Limiting ──────────────────────
class SecureLoginView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='5/m', block=True))
    def post(self, request):
        """
        Part C: Rate limited to 5 requests/minute per IP.
        Part D: Logs failed and successful login attempts.
        """
        username = request.data.get('username', '')
        password = request.data.get('password', '')
        ip = get_client_ip(request)

        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Successful login — generate JWT
            refresh = RefreshToken.for_user(user)
            logger.info(f"Successful login: user='{username}' ip={ip}")
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'message': 'Login successful.'
            })
        else:
            # Part D: Log failed attempt
            logger.warning(
                f"Failed login attempt: username='{username}' ip={ip}"
            )
            # Save to DB for audit trail
            FailedLoginAttempt.objects.create(
                ip_address=ip,
                username_attempted=username
            )
            # Count recent failures from this IP
            recent_failures = FailedLoginAttempt.objects.filter(ip_address=ip).count()
            if recent_failures >= 3:
                logger.warning(
                    f"Multiple failed login attempts detected: ip={ip} count={recent_failures}"
                )
            return Response(
                {'error': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED
            )


# ─── Part B + D: Payment Records ViewSet ────────────────────────────────────
class PaymentRecordViewSet(ModelViewSet):
    """
    Part B: Card data is stored encrypted via PaymentRecord model properties.
    Part D: All access and errors are logged.
    """
    serializer_class = PaymentRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PaymentRecord.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        ip = get_client_ip(self.request)
        logger.info(
            f"New payment record created: user='{self.request.user.username}' ip={ip}"
        )
        serializer.save(owner=self.request.user)

    def create(self, request, *args, **kwargs):
        logger.debug(f"Payment create request from user='{request.user.username}'")
        return super().create(request, *args, **kwargs)


# ─── Part E: Security Test Endpoints ────────────────────────────────────────
class SecurityTestView(APIView):
    """Part E: Endpoint to test invalid encrypted payloads."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .encryption import decrypt_field
        payload = request.data.get('encrypted_payload', '')
        ip = get_client_ip(request)

        if not payload:
            return Response({'error': 'No payload provided.'}, status=400)

        result = decrypt_field(payload)
        if result == '[DECRYPTION ERROR]':
            logger.warning(
                f"Invalid encrypted payload received: user='{request.user.username}' ip={ip}"
            )
            return Response({'error': 'Invalid encrypted payload.'}, status=400)

        return Response({'decrypted': result})
