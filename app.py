import customtkinter as ctk
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth import AuthSession
from ui.login import LoginFrame
from ui.dashboard import DashboardFrame

class SecureVaultApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        self.title("SecureVault - Personal Password Manager")
        self.geometry("960x650")
        self.minsize(850, 600)
        self.configure(fg_color="#121212")
        
        self.auth = AuthSession()
        self.current_frame = None
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.show_login_or_register()

    def clear_current_frame(self):
        if self.current_frame:
            self.current_frame.pack_forget()
            self.current_frame.destroy()
            self.current_frame = None

    def show_login_or_register(self):
        self.clear_current_frame()
        self.configure(fg_color="#121212")
        
        self.current_frame = LoginFrame(
            master=self,
            on_login_success=self.show_dashboard
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_dashboard(self):
        self.clear_current_frame()
        self.configure(fg_color="#121212")
        
        self.current_frame = DashboardFrame(
            master=self,
            on_logout=self.show_login_or_register
        )
        self.current_frame.pack(fill="both", expand=True)

    def on_closing(self):
        # Clear the encryption keys in-memory on exit
        self.auth.logout()
        self.destroy()

if __name__ == "__main__":
    app = SecureVaultApp()
    app.mainloop()
