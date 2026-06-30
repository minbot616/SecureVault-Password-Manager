import customtkinter as ctk
import pyperclip
from auth import AuthSession
from database import DatabaseManager
from encryption import EncryptionEngine
from password_generator import PasswordGenerator
from ui.widgets import InfoCard, ModernDialog, NotificationToast, StrengthMeter, CTkToolTip
from ui.add_password import AddEditPasswordDialog
from ui.settings import SettingsFrame

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, on_logout, **kwargs):
        super().__init__(master, fg_color="#121212", **kwargs)
        
        self.on_logout_callback = on_logout
        self.auth = AuthSession()
        self.db = DatabaseManager()
        self.session_key = self.auth.get_key()
        
        self.active_tab = "vault"
        self.password_visibility_map = {}
        
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.setup_sidebar()
        self.setup_content_area()
        self.show_vault()

    def setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=200,
            fg_color="#0F0F0F",
            border_width=0,
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)
        
        logo_label = ctk.CTkLabel(
            self.sidebar,
            text="🔐 SecureVault",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#FFFFFF"
        )
        logo_label.pack(anchor="w", padx=20, pady=(30, 40))
        
        self.vault_btn = self.create_sidebar_btn("Vault", "📁   Passwords", self.show_vault)
        self.vault_btn.pack(fill="x", padx=10, pady=5)
        
        self.gen_btn = self.create_sidebar_btn("Generator", "🔑   Generator", self.show_generator)
        self.gen_btn.pack(fill="x", padx=10, pady=5)
        
        self.settings_btn = self.create_sidebar_btn("Settings", "⚙️   Settings", self.show_settings)
        self.settings_btn.pack(fill="x", padx=10, pady=5)
        
        logout_btn = ctk.CTkButton(
            self.sidebar,
            text="🚪   Logout",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="transparent",
            hover_color="#EF4444",
            anchor="w",
            height=40,
            corner_radius=8,
            command=self.handle_logout
        )
        logout_btn.pack(fill="x", side="bottom", padx=10, pady=20)

    def create_sidebar_btn(self, name: str, text: str, command) -> ctk.CTkButton:
        return ctk.CTkButton(
            self.sidebar,
            text=text,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="transparent",
            hover_color="#1E1E1E",
            text_color="#9CA3AF",
            anchor="w",
            height=40,
            corner_radius=8,
            command=command
        )

    def update_sidebar_selection(self):
        buttons = {
            "vault": self.vault_btn,
            "generator": self.gen_btn,
            "settings": self.settings_btn
        }
        for tab_name, btn in buttons.items():
            if tab_name == self.active_tab:
                btn.configure(fg_color="#6366F1", text_color="#FFFFFF", hover_color="#4F46E5")
            else:
                btn.configure(fg_color="transparent", text_color="#9CA3AF", hover_color="#1E1E1E")

    def setup_content_area(self):
        self.content_container = ctk.CTkFrame(self, fg_color="transparent")
        self.content_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
    def clear_content_area(self):
        for widget in self.content_container.winfo_children():
            widget.destroy()

    def show_tab(self, tab_name: str):
        self.active_tab = tab_name
        self.update_sidebar_selection()
        self.clear_content_area()

    def show_vault(self):
        self.show_tab("vault")
        self.render_vault_view()

    def show_generator(self):
        self.show_tab("generator")
        self.render_generator_view()

    def show_settings(self):
        self.show_tab("settings")
        settings = SettingsFrame(
            self.content_container,
            session_key=self.session_key,
            on_logout=self.on_logout_callback
        )
        settings.pack(fill="both", expand=True)

    def refresh_dashboard(self):
        if self.active_tab == "vault":
            self.render_vault_view()

    def render_vault_view(self):
        self.clear_content_area()
        records = self.db.get_all_passwords()
        
        total_p = len(records)
        weak_p = 0
        categories = set()
        
        for r in records:
            categories.add(r[5] if r[5] else "Login")
            try:
                decrypted = EncryptionEngine.decrypt(r[3], self.session_key)
                score, _, _, _ = PasswordGenerator.analyze_strength(decrypted)
                if score < 2:
                    weak_p += 1
            except Exception:
                weak_p += 1
                
        num_cats = len(categories)
        
        stats_frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.columnconfigure(1, weight=1)
        stats_frame.columnconfigure(2, weight=1)
        
        self.card_total = InfoCard(stats_frame, title="Total Credentials", value=str(total_p), icon_text="📦", accent_color="#6366F1", height=100)
        self.card_total.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        
        self.card_weak = InfoCard(stats_frame, title="Weak Passwords", value=str(weak_p), icon_text="⚠️", accent_color="#EF4444", height=100)
        self.card_weak.grid(row=0, column=1, padx=5, sticky="ew")
        
        self.card_cats = InfoCard(stats_frame, title="Unique Categories", value=str(num_cats), icon_text="🏷️", accent_color="#10B981", height=100)
        self.card_cats.grid(row=0, column=2, padx=(10, 0), sticky="ew")
        
        control_frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        control_frame.pack(fill="x", pady=(0, 15))
        
        self.search_entry = ctk.CTkEntry(
            control_frame,
            placeholder_text="🔍 Search website, username, or notes...",
            height=35
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self.filter_password_list)
        
        self.cat_filter = ctk.CTkComboBox(
            control_frame,
            values=["All", "Login", "Social", "Work", "Financial", "Personal", "Secure Note"],
            height=35,
            width=130,
            command=self.filter_password_list
        )
        self.cat_filter.set("All")
        self.cat_filter.pack(side="left", padx=(0, 10))
        
        add_btn = ctk.CTkButton(
            control_frame,
            text="+ Add Password",
            fg_color="#10B981",
            hover_color="#059669",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=35,
            command=self.open_add_dialog
        )
        add_btn.pack(side="right")
        
        self.scroll_list = ctk.CTkScrollableFrame(
            self.content_container,
            fg_color="#1E1E1E",
            border_width=1,
            border_color="#2D2D2D",
            corner_radius=12
        )
        self.scroll_list.pack(fill="both", expand=True)
        
        self.populate_password_list(records)

    def populate_password_list(self, records):
        for widget in self.scroll_list.winfo_children():
            widget.destroy()
            
        if not records:
            no_records_lbl = ctk.CTkLabel(
                self.scroll_list,
                text="No credentials found. Click '+ Add Password' to get started!",
                font=ctk.CTkFont(size=14),
                text_color="#9CA3AF"
            )
            no_records_lbl.pack(pady=40)
            return

        cat_emojis = {
            "Login": "👤",
            "Social": "🌐",
            "Work": "💼",
            "Financial": "💳",
            "Personal": "🏠",
            "Secure Note": "📝"
        }

        for rec in records:
            pwd_id, website, username, enc_pwd, notes, category, _, _ = rec
            
            row_frame = ctk.CTkFrame(
                self.scroll_list,
                fg_color="#121212",
                border_width=1,
                border_color="#2A2A2A",
                corner_radius=8,
                height=65
            )
            row_frame.pack(fill="x", pady=4, padx=5)
            row_frame.pack_propagate(False)
            
            emoji = cat_emojis.get(category, "🔑")
            details_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            details_frame.pack(side="left", fill="both", expand=True, padx=15, pady=8)
            
            lbl_emoji = ctk.CTkLabel(
                details_frame,
                text=emoji,
                font=ctk.CTkFont(size=20),
                width=30
            )
            lbl_emoji.pack(side="left", padx=(0, 10))
            
            text_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
            text_frame.pack(side="left", fill="both", expand=True)
            
            lbl_web = ctk.CTkLabel(
                text_frame,
                text=website,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#FFFFFF",
                anchor="w"
            )
            lbl_web.pack(fill="x", anchor="w")
            
            meta_frame = ctk.CTkFrame(text_frame, fg_color="transparent")
            meta_frame.pack(fill="x", anchor="w")
            
            lbl_user = ctk.CTkLabel(
                meta_frame,
                text=username,
                font=ctk.CTkFont(size=12),
                text_color="#9CA3AF",
                anchor="w"
            )
            lbl_user.pack(side="left")
            
            lbl_cat_badge = ctk.CTkLabel(
                meta_frame,
                text=f" • {category}",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#6366F1"
            )
            lbl_cat_badge.pack(side="left", padx=5)
            
            actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            actions_frame.pack(side="right", fill="y", padx=10)
            
            if pwd_id not in self.password_visibility_map:
                self.password_visibility_map[pwd_id] = False
                
            pass_str = "••••••••"
            if self.password_visibility_map[pwd_id]:
                try:
                    pass_str = EncryptionEngine.decrypt(enc_pwd, self.session_key)
                except Exception:
                    pass_str = "[Decryption Failed]"
                    
            pwd_disp_lbl = ctk.CTkLabel(
                actions_frame,
                text=pass_str,
                font=ctk.CTkFont(family="Courier", size=13, weight="bold"),
                text_color="#FFFFFF",
                width=100
            )
            pwd_disp_lbl.pack(side="left", padx=15)
            
            toggle_char = "🔒" if self.password_visibility_map[pwd_id] else "👁"
            eye_btn = ctk.CTkButton(
                actions_frame,
                text=toggle_char,
                width=35,
                height=35,
                fg_color="#1E1E1E",
                hover_color="#2D2D2D",
                command=lambda p=pwd_id: self.toggle_item_password(p)
            )
            eye_btn.pack(side="left", padx=2)
            CTkToolTip(eye_btn, "Hide Password" if self.password_visibility_map[pwd_id] else "Show Password")
            
            user_btn = ctk.CTkButton(
                actions_frame,
                text="👤",
                width=35,
                height=35,
                fg_color="#1E1E1E",
                hover_color="#2D2D2D",
                command=lambda u=username: self.copy_to_clipboard(u, "Username")
            )
            user_btn.pack(side="left", padx=2)
            CTkToolTip(user_btn, "Copy Username")
            
            p_btn = ctk.CTkButton(
                actions_frame,
                text="🔑",
                width=35,
                height=35,
                fg_color="#1E1E1E",
                hover_color="#2D2D2D",
                command=lambda ep=enc_pwd: self.decrypt_and_copy(ep)
            )
            p_btn.pack(side="left", padx=2)
            CTkToolTip(p_btn, "Copy Password")
            
            edit_btn = ctk.CTkButton(
                actions_frame,
                text="✏️",
                width=35,
                height=35,
                fg_color="#1E1E1E",
                hover_color="#2D2D2D",
                command=lambda r=rec: self.open_edit_dialog(r)
            )
            edit_btn.pack(side="left", padx=2)
            CTkToolTip(edit_btn, "Edit Entry")
            
            del_btn = ctk.CTkButton(
                actions_frame,
                text="🗑️",
                width=35,
                height=35,
                fg_color="#1E1E1E",
                hover_color="#EF4444",
                text_color="#FFFFFF",
                command=lambda p=pwd_id, w=website: self.handle_delete_item(p, w)
            )
            del_btn.pack(side="left", padx=2)
            CTkToolTip(del_btn, "Delete Entry")

    def toggle_item_password(self, pwd_id: int):
        self.password_visibility_map[pwd_id] = not self.password_visibility_map[pwd_id]
        self.filter_password_list()

    def filter_password_list(self, event=None):
        q = self.search_entry.get().strip()
        cat = self.cat_filter.get()
        records = self.db.search_passwords(q, cat)
        self.populate_password_list(records)

    def copy_to_clipboard(self, text: str, field_name: str):
        pyperclip.copy(text)
        NotificationToast(self.master, f"{field_name} copied to clipboard!", bg_color="#10B981")

    def decrypt_and_copy(self, encrypted_pwd: str):
        try:
            plain_pwd = EncryptionEngine.decrypt(encrypted_pwd, self.session_key)
            self.copy_to_clipboard(plain_pwd, "Password")
        except Exception:
            NotificationToast(self.master, "Decryption error occurred.", bg_color="#EF4444")

    def open_add_dialog(self):
        AddEditPasswordDialog(self.master, self.session_key, on_save=self.render_vault_view)

    def open_edit_dialog(self, record):
        AddEditPasswordDialog(self.master, self.session_key, record=record, on_save=self.render_vault_view)

    def handle_delete_item(self, pwd_id: int, website: str):
        confirm = ModernDialog(
            self,
            title="Delete Credentials",
            message=f"Are you sure you want to delete the credentials for '{website}'? This action cannot be undone.",
            is_confirm=True
        ).get_result()
        
        if confirm:
            if self.db.delete_password(pwd_id):
                NotificationToast(self.master, "Credentials deleted successfully.", bg_color="#EF4444")
                self.render_vault_view()
            else:
                ModernDialog(self, title="Error", message="Failed to delete database entry.", is_confirm=False)

    def render_generator_view(self):
        container = ctk.CTkFrame(
            self.content_container,
            fg_color="#1E1E1E",
            border_width=1,
            border_color="#2D2D2D",
            corner_radius=12
        )
        container.pack(fill="both", expand=True, padx=40, pady=20)
        
        inner = ctk.CTkFrame(container, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=30, pady=30)
        
        lbl_title = ctk.CTkLabel(inner, text="Interactive Password Generator", font=ctk.CTkFont(size=20, weight="bold"), text_color="#FFFFFF")
        lbl_title.pack(anchor="w", pady=(0, 25))
        
        output_row = ctk.CTkFrame(inner, fg_color="transparent")
        output_row.pack(fill="x", pady=(0, 10))
        
        self.gen_output = ctk.CTkEntry(
            output_row,
            font=ctk.CTkFont(family="Courier", size=16, weight="bold"),
            height=45,
            placeholder_text="Click Generate"
        )
        self.gen_output.pack(side="left", fill="x", expand=True)
        
        btn_copy = ctk.CTkButton(
            output_row,
            text="📋 Copy",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=80,
            height=45,
            fg_color="#6366F1",
            hover_color="#4F46E5",
            command=self.copy_generated_password
        )
        btn_copy.pack(side="right", padx=(10, 0))
        CTkToolTip(btn_copy, "Copy Generated Password")
        
        self.gen_strength = StrengthMeter(inner)
        self.gen_strength.pack(fill="x", pady=(0, 25))
        
        controls_group = ctk.CTkFrame(inner, fg_color="transparent")
        controls_group.pack(fill="x", pady=(0, 25))
        
        left_side = ctk.CTkFrame(controls_group, fg_color="transparent")
        left_side.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        slider_lbl_frame = ctk.CTkFrame(left_side, fg_color="transparent")
        slider_lbl_frame.pack(fill="x", pady=(0, 5))
        
        lbl_len = ctk.CTkLabel(slider_lbl_frame, text="Password Length", font=ctk.CTkFont(size=13, weight="bold"), text_color="#9CA3AF")
        lbl_len.pack(side="left")
        
        self.lbl_len_val = ctk.CTkLabel(slider_lbl_frame, text="16", font=ctk.CTkFont(size=13, weight="bold"), text_color="#FFFFFF")
        self.lbl_len_val.pack(side="right")
        
        self.len_slider = ctk.CTkSlider(
            left_side,
            from_=8,
            to=32,
            number_of_steps=24,
            command=self.on_slider_change
        )
        self.len_slider.set(16)
        self.len_slider.pack(fill="x", pady=10)
        
        right_side = ctk.CTkFrame(controls_group, fg_color="transparent")
        right_side.pack(side="right", fill="both", expand=True, padx=(20, 0))
        
        self.chk_upper = ctk.CTkCheckBox(right_side, text="Include Uppercase Letters (A-Z)", font=ctk.CTkFont(size=12), fg_color="#6366F1")
        self.chk_upper.select()
        self.chk_upper.pack(anchor="w", pady=4)
        
        self.chk_lower = ctk.CTkCheckBox(right_side, text="Include Lowercase Letters (a-z)", font=ctk.CTkFont(size=12), fg_color="#6366F1")
        self.chk_lower.select()
        self.chk_lower.pack(anchor="w", pady=4)
        
        self.chk_digits = ctk.CTkCheckBox(right_side, text="Include Numbers (0-9)", font=ctk.CTkFont(size=12), fg_color="#6366F1")
        self.chk_digits.select()
        self.chk_digits.pack(anchor="w", pady=4)
        
        self.chk_special = ctk.CTkCheckBox(right_side, text="Include Special Symbols (!@#$)", font=ctk.CTkFont(size=12), fg_color="#6366F1")
        self.chk_special.select()
        self.chk_special.pack(anchor="w", pady=4)
        
        self.btn_gen_act = ctk.CTkButton(
            inner,
            text="Generate Secure Password",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=40,
            command=self.run_generator
        )
        self.btn_gen_act.pack(fill="x", pady=10)
        
        self.run_generator()

    def on_slider_change(self, val):
        self.lbl_len_val.configure(text=str(int(val)))
        
    def run_generator(self):
        length = int(self.len_slider.get())
        upper = self.chk_upper.get()
        lower = self.chk_lower.get()
        digits = self.chk_digits.get()
        special = self.chk_special.get()
        
        pwd = PasswordGenerator.generate(length, upper, lower, digits, special)
        
        self.gen_output.delete(0, "end")
        self.gen_output.insert(0, pwd)
        
        score, label, color, _ = PasswordGenerator.analyze_strength(pwd)
        self.gen_strength.update_strength(score, label, color)

    def copy_generated_password(self):
        text = self.gen_output.get()
        if text:
            pyperclip.copy(text)
            NotificationToast(self.master, "Password copied to clipboard!", bg_color="#10B981")

    def handle_logout(self):
        self.auth.logout()
        self.on_logout_callback()
