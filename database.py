import os
import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_dir = os.path.join(self.base_dir, "database")
        self.db_path = os.path.join(self.db_dir, "passwords.db")
        self.initialize_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def initialize_db(self):
        os.makedirs(self.db_dir, exist_ok=True)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Constraint check ensures only a single row (id=1) is in master config table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS master_config (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    salt BLOB NOT NULL,
                    verification_cipher BLOB NOT NULL
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS passwords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    website TEXT NOT NULL,
                    username_email TEXT NOT NULL,
                    encrypted_password TEXT NOT NULL,
                    notes TEXT,
                    category TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def is_registered(self) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1 FROM master_config WHERE id = 1")
                return cursor.fetchone() is not None
        except sqlite3.Error:
            return False

    def register_master(self, salt: bytes, verification_cipher: bytes) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO master_config (id, salt, verification_cipher) VALUES (1, ?, ?)",
                    (salt, verification_cipher)
                )
                conn.commit()
                return True
        except sqlite3.Error:
            return False

    def get_master_config(self):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT salt, verification_cipher FROM master_config WHERE id = 1")
                return cursor.fetchone()
        except sqlite3.Error:
            return None

    def add_password(self, website: str, username_email: str, encrypted_password: str, notes: str, category: str) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO passwords (website, username_email, encrypted_password, notes, category) VALUES (?, ?, ?, ?, ?)",
                    (website.strip(), username_email.strip(), encrypted_password, notes.strip(), category.strip())
                )
                conn.commit()
                return True
        except sqlite3.Error:
            return False

    def update_password(self, pwd_id: int, website: str, username_email: str, encrypted_password: str, notes: str, category: str) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """UPDATE passwords 
                       SET website = ?, username_email = ?, encrypted_password = ?, notes = ?, category = ?, updated_at = ?
                       WHERE id = ?""",
                    (website.strip(), username_email.strip(), encrypted_password, notes.strip(), category.strip(), datetime.now().isoformat(), pwd_id)
                )
                conn.commit()
                return True
        except sqlite3.Error:
            return False

    def delete_password(self, pwd_id: int) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM passwords WHERE id = ?", (pwd_id,))
                conn.commit()
                return True
        except sqlite3.Error:
            return False

    def get_all_passwords(self):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, website, username_email, encrypted_password, notes, category, created_at, updated_at FROM passwords ORDER BY LOWER(website)")
                return cursor.fetchall()
        except sqlite3.Error:
            return []

    def check_duplicate(self, website: str, username_email: str) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT 1 FROM passwords WHERE LOWER(website) = ? AND LOWER(username_email) = ?",
                    (website.strip().lower(), username_email.strip().lower())
                )
                return cursor.fetchone() is not None
        except sqlite3.Error:
            return False

    def search_passwords(self, query: str, category: str = "All") -> list:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                sql = "SELECT id, website, username_email, encrypted_password, notes, category, created_at, updated_at FROM passwords WHERE 1=1"
                params = []
                
                if category and category != "All":
                    sql += " AND category = ?"
                    params.append(category)
                    
                if query:
                    sql += " AND (website LIKE ? OR username_email LIKE ? OR notes LIKE ?)"
                    q = f"%{query}%"
                    params.extend([q, q, q])
                    
                sql += " ORDER BY LOWER(website)"
                cursor.execute(sql, params)
                return cursor.fetchall()
        except sqlite3.Error:
            return []

    def update_master_password(self, new_salt: bytes, new_verification_cipher: bytes, reencrypted_records: list) -> bool:
        # Wrap config modification and credential re-keying inside a database transaction
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE master_config SET salt = ?, verification_cipher = ? WHERE id = 1",
                (new_salt, new_verification_cipher)
            )
            for pwd_id, new_enc_pwd in reencrypted_records:
                cursor.execute(
                    "UPDATE passwords SET encrypted_password = ? WHERE id = ?",
                    (new_enc_pwd, pwd_id)
                )
            conn.commit()
            return True
        except sqlite3.Error:
            conn.rollback()
            return False
        finally:
            conn.close()

    def reset_database(self) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DROP TABLE IF EXISTS passwords")
                cursor.execute("DROP TABLE IF EXISTS master_config")
                conn.commit()
            self.initialize_db()
            return True
        except sqlite3.Error:
            return False
