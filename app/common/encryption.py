import base64
import hashlib
from cryptography.fernet import Fernet
from flask import current_app


def _get_fernet():
    key = current_app.config.get('ENCRYPTION_KEY', 'default-encryption-key')
    hashed = hashlib.sha256(key.encode()).digest()
    fernet_key = base64.urlsafe_b64encode(hashed)
    return Fernet(fernet_key)


def encrypt_value(plaintext):
    if plaintext is None:
        return None
    f = _get_fernet()
    return f.encrypt(plaintext.encode()).decode()


def decrypt_value(ciphertext):
    if ciphertext is None:
        return None
    f = _get_fernet()
    return f.decrypt(ciphertext.encode()).decode()


def hash_value(plaintext):
    """Deterministic hash for lookup (e.g. email search). Not reversible."""
    if plaintext is None:
        return None
    key = current_app.config.get('ENCRYPTION_KEY', 'default-encryption-key')
    return hashlib.sha256((key + plaintext.lower().strip()).encode()).hexdigest()
