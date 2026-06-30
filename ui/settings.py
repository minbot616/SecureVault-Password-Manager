import csv
import os
import customtkinter as ctk
from tkinter import filedialog
from auth import AuthSession
from database import DatabaseManager
from encryption import EncryptionEngine
from password_generator import PasswordGenerator
from ui.widgets import PasswordEntry, StrengthMeter, ModernDialog, NotificationToast

class SettingsFrame(ctk.CTkFrame):
    def __init__(self, master, session_key: bytes, on_logout=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.session_key = session_key
        self.on_logout = on_logout
        self.auth = AuthSession()
        self.db = DatabaseManager()
        
        self.scrollable = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scrollable.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.setup_ui()

    def setup_ui(self):
        title_label = ctk.CTkLabel(
            self.scrollable,
            text="Application Settings",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(anchor="w", pady=(0, 20))
        
        self.create_change_password_section()
        self.create_import_export_section()

    def create_change_password_section(self):
        section_frame = ctk.CTkFrame(self.scrollable, fg_color="#1E1E1E", border_width=1, border_color="#2D2D2D", corner_radius=12)
        section_frame.pack(fill="x", pady=(0, 20))
        
        inner = ctk.CTkFrame(section_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=20)
        
        lbl_title = ctk.CTkLabel(inner, text="Change Master Password", font=ctk.CTkFont(size=16, weight="bold"), text_color="#FFFFFF")
        lbl_title.pack(anchor="w", pady=(0, 15))
        
        grid = ctk.CTkFrame(inner, fg_color="transparent")
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        
        lbl_old = ctk.CTkLabel(grid, text="Current Master Password", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_old.grid(row=0, column=0, sticky="w", pady=(0, 5), padx=(0, 10))
        self.old_pwd_entry = PasswordEntry(grid, placeholder_text="Enter old password")
        self.old_pwd_entry.grid(row=1, column=0, sticky="ew", pady=(0, 15), padx=(0, 10))
        
        lbl_new = ctk.CTkLabel(grid, text="New Master Password", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_new.grid(row=0, column=1, sticky="w", pady=(0, 5), padx=(10, 0))
        self.new_pwd_entry = PasswordEntry(grid, placeholder_text="Enter new password")
        self.new_pwd_entry.grid(row=1, column=1, sticky="ew", pady=(0, 15), padx=(10, 0))
        self.new_pwd_entry.entry.bind("<KeyRelease>", self.check_new_pwd_strength)
        
        self.strength_meter = StrengthMeter(inner)
        self.strength_meter.pack(fill="x", pady=(0, 15))
        
        lbl_conf = ctk.CTkLabel(inner, text="Confirm New Master Password", font=ctk.CTkFont(size=12, weight="bold"), text_color="#9CA3AF")
        lbl_conf.pack(anchor="w", pady=(0, 5))
        self.confirm_pwd_entry = PasswordEntry(inner, placeholder_text="Confirm new password")
        self.confirm_pwd_entry.pack(fill="x", pady=(0, 20))
        
        self.change_pwd_btn = ctk.CTkButton(
            inner,
            text="Update Master Password",
            fg_color="#6366F1",
            hover_color="#4F46E5",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=35,
            command=self.handle_change_password
        )
        self.change_pwd_btn.pack(anchor="e")

    def check_new_pwd_strength(self, event=None):
        pwd = self.new_pwd_entry.get()
        score, label, color, feedback = PasswordGenerator.analyze_strength(pwd)
        self.strength_meter.update_strength(score, label, color)

    def handle_change_password(self):
        old = self.old_pwd_entry.get()
        new = self.new_pwd_entry.get()
        confirm = self.confirm_pwd_entry.get()
        
        if not old or not new or not confirm:
            ModernDialog(self, title="Validation Error", message="All password fields must be filled.", is_confirm=False)
            return
            
        if new != confirm:
            ModernDialog(self, title="Validation Error", message="New passwords do not match.", is_confirm=False)
            return
            
        score, _, _, _ = PasswordGenerator.analyze_strength(new)
        if score < 2:
            ModernDialog(self, title="Weak Password", message="Your new password is too weak. Please make it stronger.", is_confirm=False)
            return

        if self.auth.change_master_password(old, new):
            self.session_key = self.auth.get_key()
            
            self.old_pwd_entry.delete(0, "end")
            self.new_pwd_entry.delete(0, "end")
            self.confirm_pwd_entry.delete(0, "end")
            self.strength_meter.update_strength(0, "Empty", "#9CA3AF")
            
            NotificationToast(self.master, "Master Password changed successfully!", bg_color="#10B981")
        else:
            ModernDialog(self, title="Authentication Error", message="Current master password was incorrect or database update failed.", is_confirm=False)

    def create_import_export_section(self):
        section_frame = ctk.CTkFrame(self.scrollable, fg_color="#1E1E1E", border_width=1, border_color="#2D2D2D", corner_radius=12)
        section_frame.pack(fill="x", pady=(0, 20))
        
        inner = ctk.CTkFrame(section_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=20)
        
        lbl_title = ctk.CTkLabel(inner, text="Backup & Recovery (CSV)", font=ctk.CTkFont(size=16, weight="bold"), text_color="#FFFFFF")
        lbl_title.pack(anchor="w", pady=(0, 10))
        
        lbl_desc = ctk.CTkLabel(
            inner,
            text="Export your passwords to a local CSV file for backup, or import them from another CSV. Note: Exported files are decrypted and should be handled with caution.",
            font=ctk.CTkFont(size=12),
            text_color="#9CA3AF",
            wraplength=700,
            justify="left"
        )
        lbl_desc.pack(anchor="w", pady=(0, 20))
        
        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x")
        
        self.import_btn = ctk.CTkButton(
            btn_row,
            text="📥 Import Passwords...",
            fg_color="#2D2D2D",
            hover_color="#3D3D3D",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13),
            width=180,
            height=35,
            command=self.handle_import
        )
        self.import_btn.pack(side="left", padx=(0, 15))
        
        self.export_btn = ctk.CTkButton(
            btn_row,
            text="📤 Export Passwords...",
            fg_color="#2D2D2D",
            hover_color="#3D3D3D",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13),
            width=180,
            height=35,
            command=self.handle_export
        )
        self.export_btn.pack(side="left")

    def handle_export(self):
        records = self.db.get_all_passwords()
        if not records:
            ModernDialog(self, title="Export", message="Your vault is currently empty. Nothing to export.", is_confirm=False)
            return

        confirm = ModernDialog(
            self,
            title="Warning",
            message="Exporting will save all passwords as plain-text in a CSV. Anyone with access to this file can view them. Do you wish to proceed?",
            is_confirm=True
        ).get_result()
        
        if not confirm:
            return

        file_path = filedialog.asksaveasfilename(
            parent=self.master,
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Save Exported Passwords"
        )
        
        if not file_path:
            return

        try:
            with open(file_path, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Website/App", "Username/Email", "Password", "Category", "Notes"])
                
                for rec in records:
                    website, username_email, encrypted_pwd, notes, category = rec[1], rec[2], rec[3], rec[4], rec[5]
                    try:
                        plain_pwd = EncryptionEngine.decrypt(encrypted_pwd, self.session_key)
                    except Exception:
                        plain_pwd = "[Decryption Failed]"
                    writer.writerow([website, username_email, plain_pwd, category, notes])
            
            NotificationToast(self.master, "Vault exported successfully!", bg_color="#10B981")
        except Exception as e:
            ModernDialog(self, title="Export Error", message=f"Failed to export: {str(e)}", is_confirm=False)

    def handle_import(self):
        file_path = filedialog.askopenfilename(
            parent=self.master,
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Select CSV to Import"
        )
        
        if not file_path:
            return

        imported_count = 0
        skipped_count = 0
        
        try:
            with open(file_path, mode="r", newline="", encoding="utf-8") as file:
                reader = csv.reader(file)
                header = next(reader, None)
                
                has_header = False
                if header and len(header) >= 3:
                    if "web" in header[0].lower() or "user" in header[1].lower():
                        has_header = True
                        
                if not has_header:
                    file.seek(0)
                
                for row in reader:
                    if not row or len(row) < 3:
                        continue
                        
                    website = row[0].strip()
                    username = row[1].strip()
                    password = row[2]
                    category = row[3].strip() if len(row) > 3 else "Login"
                    notes = row[4].strip() if len(row) > 4 else ""
                    
                    if not website or not username or not password:
                        skipped_count += 1
                        continue
                        
                    if self.db.check_duplicate(website, username):
                        skipped_count += 1
                        continue
                        
                    enc_pwd = EncryptionEngine.encrypt(password, self.session_key)
                    if self.db.add_password(website, username, enc_pwd, notes, category):
                        imported_count += 1
                    else:
                        skipped_count += 1

            msg = f"Import process complete!\n\nSuccessfully Imported: {imported_count}\nSkipped/Duplicates: {skipped_count}"
            ModernDialog(self, title="Import Complete", message=msg, is_confirm=False)
            
            if hasattr(self.master, "refresh_dashboard"):
                self.master.refresh_dashboard()
            elif hasattr(self.master.master, "refresh_dashboard"):
                self.master.master.refresh_dashboard()

        except Exception as e:
            ModernDialog(self, title="Import Error", message=f"Failed to import: {str(e)}", is_confirm=False)
