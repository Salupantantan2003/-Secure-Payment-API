# Secure Payment API
### Lab Activity 2 — API Security, Encryption, and Security Best Practices

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create demo users + data
```bash
python manage.py shell < setup_demo.py
```

### 4. Start server
```bash
python manage.py runserver
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/login/ | Rate-limited login (5/min) |
| POST | /api/token/ | JWT token obtain |
| POST | /api/token/refresh/ | JWT token refresh |
| GET | /api/payments/ | List own payments |
| POST | /api/payments/ | Create encrypted payment |
| POST | /api/security/test-payload/ | Test encrypted payload |

---

## Part E: Security Testing with Postman

### Test 1 — Access without authentication
```
GET http://127.0.0.1:8000/api/payments/
(No Authorization header)
Expected: 401 Unauthorized
```

### Test 2 — Rate limiting (brute force)
```
POST http://127.0.0.1:8000/api/auth/login/
Body: {"username": "wrong", "password": "wrong"}
Repeat 6+ times → Expected: 429 Too Many Requests
```

### Test 3 — Invalid encrypted payload
```
POST http://127.0.0.1:8000/api/security/test-payload/
Authorization: Bearer <token>
Body: {"encrypted_payload": "this-is-not-encrypted"}
Expected: 400 Bad Request + security log entry
```

### Test 4 — Valid payment creation
```
POST http://127.0.0.1:8000/api/payments/
Authorization: Bearer <token>
Body: {
  "card_number": "4111-1111-1111-1111",
  "card_holder": "Juan Dela Cruz",
  "amount": "1500.00",
  "currency": "PHP"
}
Expected: 201 Created (card stored encrypted, response shows **** **** **** 1111)
```

---

## Sample Users

| Username | Password | Role |
|----------|----------|------|
| admin_user | Admin@1234 | Admin |
| customer_one | Customer@1234 | Customer |
| customer_two | Customer@5678 | Customer |

---

## Security Logs
Check `security.log` in project root for all security events.

## Project Structure
```
secure_payment_api/
├── manage.py
├── requirements.txt
├── setup_demo.py
├── security.log          (auto-generated on first run)
├── README.md
├── payment_api/
│   ├── settings.py       (Part A: Argon2, Part D: Logging config)
│   └── urls.py
└── payments/
    ├── encryption.py     (Part B: Fernet encryption/decryption)
    ├── models.py         (Part B: Encrypted fields)
    ├── views.py          (Part C: Rate limiting, Part D: Logging)
    ├── serializers.py    (Card masking)
    └── urls.py
```
