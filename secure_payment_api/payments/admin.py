from django.contrib import admin
from .models import PaymentRecord, FailedLoginAttempt

@admin.register(PaymentRecord)
class PaymentRecordAdmin(admin.ModelAdmin):
    list_display = ['owner', 'amount', 'currency', 'created_at']
    list_filter = ['currency']

@admin.register(FailedLoginAttempt)
class FailedLoginAttemptAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'username_attempted', 'timestamp']
    list_filter = ['ip_address']
