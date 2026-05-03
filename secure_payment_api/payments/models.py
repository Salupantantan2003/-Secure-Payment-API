"""
Part B: Secure Payment Model
Sensitive fields (card_number, card_holder) are stored encrypted using Fernet.
"""
from django.db import models
from django.contrib.auth.models import User
from .encryption import encrypt_field, decrypt_field


class PaymentRecord(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')

    # Stored encrypted in DB (Part B)
    _card_number = models.TextField(db_column='card_number')
    _card_holder = models.TextField(db_column='card_holder')

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='PHP')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    # Property: auto-encrypts on set, auto-decrypts on get
    @property
    def card_number(self):
        return decrypt_field(self._card_number)

    @card_number.setter
    def card_number(self, value):
        self._card_number = encrypt_field(value)

    @property
    def card_holder(self):
        return decrypt_field(self._card_holder)

    @card_holder.setter
    def card_holder(self, value):
        self._card_holder = encrypt_field(value)

    def __str__(self):
        return f"Payment by {self.owner.username} — {self.currency} {self.amount}"


class FailedLoginAttempt(models.Model):
    """Part D: Track failed login attempts for security logging."""
    ip_address = models.GenericIPAddressField()
    username_attempted = models.CharField(max_length=150)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Failed login from {self.ip_address} at {self.timestamp}"
