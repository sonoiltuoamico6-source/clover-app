import os
import base64
from cryptography.fernet import Fernet

def get_encryption_engine():
    """
    Creates the encryption 'Key' based on your Master Secret.
    If no secret exists in .env, it defaults to a local fallback.
    """
    secret = os.getenv("CLOVER_MASTER_SECRET", "super-secret-fallback-key-must-be-32-url-safe-base64-chars==")
    # Ensure key is correctly padded/formatted for Fernet
    key = base64.urlsafe_b64encode(secret.encode()[:32].ljust(32, b'='))
    return Fernet(key)

def encrypt_credential(plain_text):
    """
    Scrambles your sensitive API keys and third-party tokens into unreadable ciphertext.
    """
    fernet = get_encryption_engine()
    return fernet.encrypt(plain_text.encode()).decode()

def decrypt_credential(cipher_text):
    """
    Turns the scrambled text back into the original key or token when needed.
    """
    fernet = get_encryption_engine()
    return fernet.decrypt(cipher_text.encode()).decode()