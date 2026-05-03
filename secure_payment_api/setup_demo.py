"""
Run this after migrations to create sample users and demo payment data.
Usage: python manage.py shell < setup_demo.py
"""
from django.contrib.auth.models import User
from payments.models import PaymentRecord

# Create sample users
users_data = [
    {'username': 'admin_user',   'password': 'Admin@1234',   'is_staff': True},
    {'username': 'customer_one', 'password': 'Customer@1234', 'is_staff': False},
    {'username': 'customer_two', 'password': 'Customer@5678', 'is_staff': False},
]

for u in users_data:
    user, created = User.objects.get_or_create(username=u['username'])
    if created:
        user.set_password(u['password'])
        user.is_staff = u['is_staff']
        user.save()
        print(f"[OK] User '{u['username']}' created.")
    else:
        print(f"[--] User '{u['username']}' already exists.")

# Create demo encrypted payment records
customer = User.objects.get(username='customer_one')
record = PaymentRecord(owner=customer, amount=1500.00, currency='PHP')
record.card_number = '4111-1111-1111-1111'   # auto-encrypted on save
record.card_holder = 'Juan Dela Cruz'         # auto-encrypted on save
record.save()
print(f"[OK] Demo payment record created (card stored encrypted in DB).")

print("\nSetup complete! Credentials:")
for u in users_data:
    print(f"  username={u['username']:<15} password={u['password']}")
