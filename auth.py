from database import DatabaseManager
from encryption import EncryptionEngine

class AuthSession:
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(AuthSession, cls).__new__(cls, *args, **kwargs)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.db = DatabaseManager()
        self.session_key = None
        self.is_logged_in = False
        self._initialized = True

    def register(self, master_password: str) -> bool:
        if self.db.is_registered():
            return False

        salt = EncryptionEngine.generate_salt()
        derived_key = EncryptionEngine.derive_key(master_password, salt)
        verification_cipher = EncryptionEngine.create_verification_cipher(derived_key)
        
        success = self.db.register_master(salt, verification_cipher)
        if success:
            self.session_key = derived_key
            self.is_logged_in = True
            return True
        return False

    def login(self, master_password: str) -> bool:
        config = self.db.get_master_config()
        if not config:
            return False
            
        salt, verification_cipher = config
        derived_key = EncryptionEngine.derive_key(master_password, salt)
        
        if EncryptionEngine.verify_master_password(derived_key, verification_cipher):
            self.session_key = derived_key
            self.is_logged_in = True
            return True
        return False

    def logout(self):
        self.session_key = None
        self.is_logged_in = False

    def get_key(self) -> bytes:
        if not self.is_logged_in or not self.session_key:
            raise ValueError("No active session. Please log in first.")
        return self.session_key

    def change_master_password(self, old_master_password: str, new_master_password: str) -> bool:
        if not self.is_logged_in:
            return False
            
        config = self.db.get_master_config()
        if not config:
            return False
            
        salt, verification_cipher = config
        old_derived_key = EncryptionEngine.derive_key(old_master_password, salt)
        
        if not EncryptionEngine.verify_master_password(old_derived_key, verification_cipher):
            return False
            
        records = self.db.get_all_passwords()
        reencrypted_records = []
        
        try:
            for rec in records:
                pwd_id = rec[0]
                encrypted_pwd = rec[3]
                plaintext_pwd = EncryptionEngine.decrypt(encrypted_pwd, old_derived_key)
                reencrypted_records.append((pwd_id, plaintext_pwd))
        except Exception:
            return False
            
        new_salt = EncryptionEngine.generate_salt()
        new_derived_key = EncryptionEngine.derive_key(new_master_password, new_salt)
        new_verification_cipher = EncryptionEngine.create_verification_cipher(new_derived_key)
        
        final_records = []
        for pwd_id, plaintext_pwd in reencrypted_records:
            new_encrypted_pwd = EncryptionEngine.encrypt(plaintext_pwd, new_derived_key)
            final_records.append((pwd_id, new_encrypted_pwd))
            
        success = self.db.update_master_password(new_salt, new_verification_cipher, final_records)
        if success:
            self.session_key = new_derived_key
            return True
        return False
