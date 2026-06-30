import customtkinter as ctk
from database import DatabaseManager
from encryption import EncryptionEngine
from password_generator import PasswordGenerator
from ui.widgets import PasswordEntry, StrengthMeter, ModernDialog

class AddEditPasswordDialog(ctk.CTkToplevel):
    def __init__(self, master, session_key: bytes, record=None, on_save=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.session_key = session_key
        self.record = record
        self.on_save = on_save
        self.db = DatabaseManager()
        
        self.title("Edit Credentials" if self.record else "Add Credentials")
        self.geometry("520x650")
        self.resizable(False, False)
        self.configure(fg_color="#121212")
        
        if master:
            x = master.winfo_x() + (master.winfo_width() // 2) - 260
            y = master.winfo_y() + (master.winfo_height() // 2) - 325
            self.geometry(f"+{x}+{y}")
            
        self.transient(master)
        self.grab_set()
        self.focus_force()
        
        self.setup_ui()
        
        if self.record:
            self.load_record_data()

    def setup_ui(self):
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=25)
        
        header_text = "Edit Password Entry" if self.record else "Add Password Entry"
        self.header_label = ctk.CTkLabel(
            container,
            text=header_text,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#FFFFFF"
        )
        self.header_label.pack(anchor="w", pady=(0, 20))
        
        lbl_web = ctk.CTkLabel(container, text="Website / Application *", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_web.pack(anchor="w", pady=(0, 5))
        self.web_entry = ctk.CTkEntry(container, placeholder_text="e.g. google.com", height=40)
        self.web_entry.pack(fill="x", pady=(0, 15))
        
        lbl_user = ctk.CTkLabel(container, text="Username / Email *", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_user.pack(anchor="w", pady=(0, 5))
        self.user_entry = ctk.CTkEntry(container, placeholder_text="e.g. user@gmail.com", height=40)
        self.user_entry.pack(fill="x", pady=(0, 15))
        
        lbl_pass = ctk.CTkLabel(container, text="Password *", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_pass.pack(anchor="w", pady=(0, 5))
        
        pass_row = ctk.CTkFrame(container, fg_color="transparent")
        pass_row.pack(fill="x", pady=(0, 5))
        
        self.pass_entry = PasswordEntry(pass_row, placeholder_text="Enter password")
        self.pass_entry.pack(side="left", fill="x", expand=True)
        self.pass_entry.entry.bind("<KeyRelease>", self.on_password_keypress)
        
        self.gen_btn = ctk.CTkButton(
            pass_row,
            text="Generate",
            width=80,
            height=40,
            fg_color="#6366F1",
            hover_color="#4F46E5",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.generate_secure_password
        )
        self.gen_btn.pack(side="right", padx=(5, 0))
        
        self.strength_meter = StrengthMeter(container)
        self.strength_meter.pack(fill="x", pady=(0, 15))
        
        lbl_cat = ctk.CTkLabel(container, text="Category", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_cat.pack(anchor="w", pady=(0, 5))
        self.cat_combo = ctk.CTkComboBox(
            container,
            values=["Login", "Social", "Work", "Financial", "Personal", "Secure Note"],
            height=40
        )
        self.cat_combo.set("Login")
        self.cat_combo.pack(fill="x", pady=(0, 15))
        
        lbl_notes = ctk.CTkLabel(container, text="Notes", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_notes.pack(anchor="w", pady=(0, 5))
        self.notes_entry = ctk.CTkEntry(container, placeholder_text="Optional details...", height=40)
        self.notes_entry.pack(fill="x", pady=(0, 25))
        
        btn_row = ctk.CTkFrame(container, fg_color="transparent")
        btn_row.pack(fill="x", side="bottom")
        
        self.cancel_btn = ctk.CTkButton(
            btn_row,
            text="Cancel",
            fg_color="#2D2D2D",
            hover_color="#3D3D3D",
            text_color="#FFFFFF",
            height=40,
            command=self.destroy
        )
        self.cancel_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.save_btn = ctk.CTkButton(
            btn_row,
            text="Save Entry",
            fg_color="#10B981",
            hover_color="#059669",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=40,
            command=self.save_entry
        )
        self.save_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))

    def load_record_data(self):
        _, website, username_email, encrypted_password, notes, category, _, _ = self.record
        
        self.web_entry.insert(0, website)
        self.user_entry.insert(0, username_email)
        
        try:
            plain_pwd = EncryptionEngine.decrypt(encrypted_password, self.session_key)
            self.pass_entry.insert(0, plain_pwd)
            self.on_password_keypress()
        except Exception:
            self.pass_entry.insert(0, "")
            
        self.cat_combo.set(category if category else "Login")
        self.notes_entry.insert(0, notes if notes else "")

    def on_password_keypress(self, event=None):
        pwd = self.pass_entry.get()
        score, label, color, feedback = PasswordGenerator.analyze_strength(pwd)
        self.strength_meter.update_strength(score, label, color)

    def generate_secure_password(self):
        pwd = PasswordGenerator.generate(length=16, use_upper=True, use_lower=True, use_digits=True, use_special=True)
        self.pass_entry.delete(0, "end")
        self.pass_entry.insert(0, pwd)
        self.on_password_keypress()

    def save_entry(self):
        website = self.web_entry.get().strip()
        username = self.user_entry.get().strip()
        password = self.pass_entry.get()
        category = self.cat_combo.get().strip()
        notes = self.notes_entry.get().strip()
        
        if not website or not username or not password:
            ModernDialog(
                self,
                title="Input Error",
                message="Fields marked with * (Website, Username, Password) are required.",
                is_confirm=False
            )
            return
            
        try:
            encrypted_password = EncryptionEngine.encrypt(password, self.session_key)
        except Exception:
            ModernDialog(
                self,
                title="Encryption Error",
                message="Failed to encrypt password. Try again.",
                is_confirm=False
            )
            return

        is_duplicate = False
        if not self.record:
            is_duplicate = self.db.check_duplicate(website, username)
        else:
            old_web = self.record[1]
            old_user = self.record[2]
            if website.lower() != old_web.lower() or username.lower() != old_user.lower():
                is_duplicate = self.db.check_duplicate(website, username)
                
        if is_duplicate:
            confirm = ModernDialog(
                self,
                title="Duplicate Entry",
                message=f"An entry for website '{website}' and username '{username}' already exists. Save anyway?",
                is_confirm=True
            ).get_result()
            if not confirm:
                return

        if self.record:
            pwd_id = self.record[0]
            success = self.db.update_password(pwd_id, website, username, encrypted_password, notes, category)
        else:
            success = self.db.add_password(website, username, encrypted_password, notes, category)
            
        if success:
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            ModernDialog(
                self,
                title="Database Error",
                message="Failed to write entry to database.",
                is_confirm=False
            )
