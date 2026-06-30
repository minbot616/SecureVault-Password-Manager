import os
import base64
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet, InvalidToken

class EncryptionEngine:
    VERIFICATION_TOKEN = "master_pwd_verification_token"

    @staticmethod
    def generate_salt() -> bytes:
        return os.urandom(16)

    @staticmethod
    def derive_key(master_password: str, salt: bytes) -> bytes:
        # Standard PBKDF2 with SHA-256 (100k iterations is typical for secure password derivation)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000
        )
        key = kdf.derive(master_password.encode())
        return base64.urlsafe_b64encode(key)

    @classmethod
    def create_verification_cipher(cls, derived_key: bytes) -> bytes:
        f = Fernet(derived_key)
        return f.encrypt(cls.VERIFICATION_TOKEN.encode())

    @classmethod
    def verify_master_password(cls, derived_key: bytes, verification_cipher: bytes) -> bool:
        try:
            f = Fernet(derived_key)
            decrypted = f.decrypt(verification_cipher).decode()
            return decrypted == cls.VERIFICATION_TOKEN
        except (InvalidToken, ValueError, TypeError):
            return False

    @staticmethod
    def encrypt(plaintext: str, key: bytes) -> str:
        if not plaintext:
            return ""
        f = Fernet(key)
        return f.encrypt(plaintext.encode()).decode()

    @staticmethod
    def decrypt(ciphertext: str, key: bytes) -> str:
        if not ciphertext:
            return ""
        try:
            f = Fernet(key.encode() if isinstance(key, str) else key)
            return f.decrypt(ciphertext.encode() if isinstance(ciphertext, str) else ciphertext).decode()
        except Exception as e:
            raise ValueError("Failed to decrypt data. Invalid key or corrupted data.") from e
