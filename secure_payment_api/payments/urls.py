from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SecureLoginView, PaymentRecordViewSet, SecurityTestView

router = DefaultRouter()
router.register(r'payments', PaymentRecordViewSet, basename='payment')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', SecureLoginView.as_view(), name='secure_login'),
    path('security/test-payload/', SecurityTestView.as_view(), name='test_payload'),
]
