import customtkinter as ctk
import time
from auth import AuthSession
from ui.widgets import PasswordEntry, StrengthMeter, ModernDialog
from password_generator import PasswordGenerator

class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login_success, **kwargs):
        super().__init__(master, fg_color="#121212", **kwargs)
        
        self.on_login_success = on_login_success
        self.auth = AuthSession()
        self.failed_attempts = 0
        self.lockout_time = 0
        
        self.container = ctk.CTkFrame(
            self,
            fg_color="#1E1E1E",
            border_width=1,
            border_color="#2D2D2D",
            corner_radius=16,
            width=420,
            height=500
        )
        self.container.place(relx=0.5, rely=0.5, anchor="center")
        self.container.pack_propagate(False)
        
        self.setup_ui()

    def setup_ui(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        if self.auth.db.is_registered():
            self.show_login_screen()
        else:
            self.show_registration_screen()

    def show_login_screen(self):
        icon_label = ctk.CTkLabel(self.container, text="🔐", font=ctk.CTkFont(size=48))
        icon_label.pack(pady=(40, 5))

        title_label = ctk.CTkLabel(
            self.container,
            text="SecureVault Login",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(pady=(0, 5))

        subtitle_label = ctk.CTkLabel(
            self.container,
            text="Unlock your password vault",
            font=ctk.CTkFont(size=13),
            text_color="#9CA3AF"
        )
        subtitle_label.pack(pady=(0, 30))

        input_label = ctk.CTkLabel(
            self.container,
            text="Master Password",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#FFFFFF"
        )
        input_label.pack(anchor="w", padx=40, pady=(0, 5))

        self.login_pwd = PasswordEntry(self.container, placeholder_text="Enter master password")
        self.login_pwd.pack(fill="x", padx=40, pady=(0, 10))

        self.error_label = ctk.CTkLabel(
            self.container,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#EF4444"
        )
        self.error_label.pack(pady=(0, 10))

        self.unlock_btn = ctk.CTkButton(
            self.container,
            text="Unlock Vault",
            fg_color="#6366F1",
            hover_color="#4F46E5",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            command=self.handle_login
        )
        self.unlock_btn.pack(fill="x", padx=40, pady=(0, 15))

        reset_btn = ctk.CTkButton(
            self.container,
            text="Reset Database...",
            fg_color="transparent",
            hover_color="#2A2A2A",
            text_color="#9CA3AF",
            font=ctk.CTkFont(size=12, underline=True),
            height=25,
            command=self.handle_reset
        )
        reset_btn.pack(pady=(0, 20))

    def show_registration_screen(self):
        icon_label = ctk.CTkLabel(self.container, text="🆕", font=ctk.CTkFont(size=42))
        icon_label.pack(pady=(20, 5))

        title_label = ctk.CTkLabel(
            self.container,
            text="Initialize SecureVault",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(pady=(0, 5))

        subtitle = "Create a strong master password.\nIf lost, your database cannot be recovered!"
        subtitle_label = ctk.CTkLabel(
            self.container,
            text=subtitle,
            font=ctk.CTkFont(size=12),
            text_color="#F59E0B"
        )
        subtitle_label.pack(pady=(0, 15))

        label1 = ctk.CTkLabel(self.container, text="Master Password", font=ctk.CTkFont(size=11, weight="bold"), text_color="#FFFFFF")
        label1.pack(anchor="w", padx=40, pady=(0, 2))
        
        self.reg_pwd1 = PasswordEntry(self.container, placeholder_text="Create password")
        self.reg_pwd1.pack(fill="x", padx=40, pady=(0, 5))
        self.reg_pwd1.entry.bind("<KeyRelease>", self.check_reg_password_strength)

        self.strength_meter = StrengthMeter(self.container)
        self.strength_meter.pack(fill="x", padx=40, pady=(0, 8))

        label2 = ctk.CTkLabel(self.container, text="Confirm Master Password", font=ctk.CTkFont(size=11, weight="bold"), text_color="#FFFFFF")
        label2.pack(anchor="w", padx=40, pady=(0, 2))
        
        self.reg_pwd2 = PasswordEntry(self.container, placeholder_text="Confirm password")
        self.reg_pwd2.pack(fill="x", padx=40, pady=(0, 15))

        self.reg_error_label = ctk.CTkLabel(
            self.container,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#EF4444"
        )
        self.reg_error_label.pack(pady=(0, 10))

        register_btn = ctk.CTkButton(
            self.container,
            text="Create Vault",
            fg_color="#10B981",
            hover_color="#059669",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            command=self.handle_registration
        )
        register_btn.pack(fill="x", padx=40, pady=(0, 20))

    def check_reg_password_strength(self, event=None):
        pwd = self.reg_pwd1.get()
        score, label, color, feedback = PasswordGenerator.analyze_strength(pwd)
        self.strength_meter.update_strength(score, label, color)

    def handle_login(self):
        current_time = time.time()
        if current_time < self.lockout_time:
            remaining = int(self.lockout_time - current_time)
            self.error_label.configure(text=f"Locked out. Try again in {remaining}s.")
            return

        password = self.login_pwd.get()
        if not password:
            self.error_label.configure(text="Password cannot be empty.")
            return

        if self.auth.login(password):
            self.failed_attempts = 0
            self.error_label.configure(text="")
            self.on_login_success()
        else:
            self.failed_attempts += 1
            self.login_pwd.delete(0, "end")
            
            if self.failed_attempts >= 3:
                self.lockout_time = time.time() + 15
                self.error_label.configure(text="Too many failed attempts. Locked out for 15s.")
            else:
                attempts_left = 3 - self.failed_attempts
                self.error_label.configure(text=f"Incorrect password. {attempts_left} attempt(s) left.")

    def handle_registration(self):
        pwd1 = self.reg_pwd1.get()
        pwd2 = self.reg_pwd2.get()

        if not pwd1:
            self.reg_error_label.configure(text="Password cannot be empty.")
            return

        if pwd1 != pwd2:
            self.reg_error_label.configure(text="Passwords do not match.")
            return

        score, label, color, feedback = PasswordGenerator.analyze_strength(pwd1)
        if score < 2:
            feedback_str = feedback[0] if feedback else "Password is too weak."
            self.reg_error_label.configure(text=f"Weak password: {feedback_str}")
            return

        if self.auth.register(pwd1):
            self.reg_error_label.configure(text="")
            self.on_login_success()
        else:
            self.reg_error_label.configure(text="Registration failed. Try again.")

    def handle_reset(self):
        confirm1 = ModernDialog(
            self,
            title="Wipe Database?",
            message="WARNING: This will permanently delete ALL saved passwords. This action CANNOT be undone.",
            is_confirm=True
        ).get_result()
        
        if not confirm1:
            return

        confirm2 = ModernDialog(
            self,
            title="Confirm Reset",
            message="Are you absolutely sure you want to delete your vault? You will lose all credentials.",
            is_confirm=True
        ).get_result()

        if confirm2:
            if self.auth.db.reset_database():
                self.auth.logout()
                self.setup_ui()
                ModernDialog(
                    self,
                    title="Database Reset Complete",
                    message="Vault has been wiped and reset. Please set up a new master password.",
                    is_confirm=False
                )
            else:
                ModernDialog(
                    self,
                    title="Error",
                    message="Failed to reset database.",
                    is_confirm=False
                )
