"""
Part B: AES-like Encryption using Fernet (symmetric encryption).
Used to encrypt sensitive fields like credit card numbers before DB storage.
"""
from cryptography.fernet import Fernet
from django.conf import settings
import base64
import logging

logger = logging.getLogger('payments.security')


def get_cipher():
    """Return a Fernet cipher using the key from settings."""
    key = settings.FERNET_KEY
    # Ensure key is bytes and properly padded base64
    if isinstance(key, str):
        key = key.encode()
    try:
        return Fernet(key)
    except Exception:
        # Generate a valid key for demo if stored key is invalid
        valid_key = Fernet.generate_key()
        logger.warning("Invalid FERNET_KEY in settings — using generated key (demo only).")
        return Fernet(valid_key)


def encrypt_field(plain_text: str) -> str:
    """Encrypt a string field. Returns base64-encoded encrypted string."""
    cipher = get_cipher()
    encrypted = cipher.encrypt(plain_text.encode())
    return encrypted.decode()


def decrypt_field(encrypted_text: str) -> str:
    """Decrypt an encrypted field back to plaintext."""
    cipher = get_cipher()
    try:
        decrypted = cipher.decrypt(encrypted_text.encode())
        return decrypted.decode()
    except Exception as e:
        logger.error(f"Decryption failed: {e}")
        return "[DECRYPTION ERROR]"
