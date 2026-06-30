import customtkinter as ctk
import tkinter as tk

class PasswordEntry(ctk.CTkFrame):
    def __init__(self, master, placeholder_text="Password", **kwargs):
        super().__init__(master, fg_color="transparent")
        
        self.entry = ctk.CTkEntry(
            self, 
            placeholder_text=placeholder_text,
            show="*",
            height=40,
            **kwargs
        )
        self.entry.pack(side="left", fill="x", expand=True)
        
        self.show_button = ctk.CTkButton(
            self,
            text="👁",
            width=40,
            height=40,
            fg_color="#2D2D2D",
            hover_color="#3D3D3D",
            text_color="#FFFFFF",
            command=self.toggle_visibility
        )
        self.show_button.pack(side="right", padx=(5, 0))
        
        self.is_hidden = True

    def toggle_visibility(self):
        if self.is_hidden:
            self.entry.configure(show="")
            self.show_button.configure(text="🔒")
            self.is_hidden = False
        else:
            self.entry.configure(show="*")
            self.show_button.configure(text="👁")
            self.is_hidden = True

    def get(self) -> str:
        return self.entry.get()

    def delete(self, first, last=None):
        self.entry.delete(first, last)

    def insert(self, index, string):
        self.entry.insert(index, string)
        
    def configure(self, **kwargs):
        if "state" in kwargs:
            self.entry.configure(state=kwargs["state"])
        if "placeholder_text" in kwargs:
            self.entry.configure(placeholder_text=kwargs["placeholder_text"])


class StrengthMeter(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        
        self.progress_bar = ctk.CTkProgressBar(self, height=8, corner_radius=4)
        self.progress_bar.grid(row=0, column=0, sticky="ew", pady=(5, 5))
        self.progress_bar.set(0)
        
        self.label = ctk.CTkLabel(
            self,
            text="Empty",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#9CA3AF"
        )
        self.label.grid(row=0, column=1, sticky="e", padx=(10, 0))
        
    def update_strength(self, score: int, label: str, color_code: str):
        val = max(0.1, (score + 1) / 5.0) if score >= 0 else 0
        if score == 0 and label == "Empty":
            val = 0
            
        self.progress_bar.set(val)
        self.progress_bar.configure(progress_color=color_code)
        self.label.configure(text=label, text_color=color_code)


class InfoCard(ctk.CTkFrame):
    def __init__(self, master, title: str, value: str, icon_text: str = "", accent_color: str = "#6366F1", **kwargs):
        super().__init__(master, fg_color="#1E1E1E", border_width=1, border_color="#2D2D2D", corner_radius=12, **kwargs)
        
        self.pack_propagate(False)
        
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=15)
        
        header_frame = ctk.CTkFrame(inner, fg_color="transparent")
        header_frame.pack(fill="x", anchor="w")
        
        if icon_text:
            self.icon = ctk.CTkLabel(
                header_frame,
                text=icon_text,
                font=ctk.CTkFont(size=20),
                text_color=accent_color
            )
            self.icon.pack(side="left", padx=(0, 8))
            
        self.title_label = ctk.CTkLabel(
            header_frame,
            text=title,
            font=ctk.CTkFont(size=13, weight="normal"),
            text_color="#9CA3AF"
        )
        self.title_label.pack(side="left", fill="x")
        
        self.val_label = ctk.CTkLabel(
            inner,
            text=value,
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#FFFFFF"
        )
        self.val_label.pack(fill="x", anchor="w", pady=(10, 0))

    def update_value(self, new_value: str):
        self.val_label.configure(text=new_value)


class ModernDialog(ctk.CTkToplevel):
    def __init__(self, master, title: str, message: str, is_confirm: bool = False, **kwargs):
        super().__init__(master, **kwargs)
        
        self.title(title)
        self.geometry("400x200")
        self.resizable(False, False)
        self.configure(fg_color="#121212")
        
        if master:
            x = master.winfo_x() + (master.winfo_width() // 2) - 200
            y = master.winfo_y() + (master.winfo_height() // 2) - 100
            self.geometry(f"+{x}+{y}")
            
        self.transient(master)
        self.grab_set()
        
        self.result = False
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.msg_label = ctk.CTkLabel(
            self.content_frame,
            text=message,
            font=ctk.CTkFont(size=14),
            text_color="#FFFFFF",
            wraplength=360,
            justify="center"
        )
        self.msg_label.pack(fill="both", expand=True, pady=(0, 20))
        
        self.button_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.button_frame.pack(fill="x", side="bottom")
        
        if is_confirm:
            self.cancel_btn = ctk.CTkButton(
                self.button_frame,
                text="Cancel",
                fg_color="#2D2D2D",
                hover_color="#3D3D3D",
                text_color="#FFFFFF",
                height=35,
                command=self.on_cancel
            )
            self.cancel_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
            
            self.confirm_btn = ctk.CTkButton(
                self.button_frame,
                text="Confirm",
                fg_color="#EF4444",
                hover_color="#DC2626",
                text_color="#FFFFFF",
                height=35,
                command=self.on_confirm
            )
            self.confirm_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))
        else:
            self.ok_btn = ctk.CTkButton(
                self.button_frame,
                text="OK",
                fg_color="#6366F1",
                hover_color="#4F46E5",
                text_color="#FFFFFF",
                height=35,
                command=self.on_confirm
            )
            self.ok_btn.pack(fill="x", expand=True)

    def on_confirm(self):
        self.result = True
        self.destroy()

    def on_cancel(self):
        self.result = False
        self.destroy()

    def get_result(self) -> bool:
        self.wait_window()
        return self.result


class NotificationToast(ctk.CTkFrame):
    def __init__(self, master, message: str, bg_color: str = "#10B981", duration_ms: int = 2000, **kwargs):
        super().__init__(master, fg_color=bg_color, corner_radius=8, height=40, **kwargs)
        
        self.label = ctk.CTkLabel(
            self,
            text=message,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            padx=15
        )
        self.label.pack(fill="both", expand=True)
        self.place(relx=0.5, rely=0.9, anchor="s")
        
        self.after(duration_ms, self.destroy)


class CTkToolTip:
    def __init__(self, widget, text, delay=350):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tooltip_window = None
        self.id = None
        
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.widget.bind("<ButtonPress>", self.leave)

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hide()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(self.delay, self.show)

    def unschedule(self):
        id_ = self.id
        self.id = None
        if id_:
            self.widget.after_cancel(id_)

    def show(self):
        if self.tooltip_window:
            return
            
        x = self.widget.winfo_rootx() + 5
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        
        self.tooltip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        tw.configure(bg="#2D2D2D")
        
        label = tk.Label(
            tw,
            text=self.text,
            justify='left',
            background="#1E1E1E",
            foreground="#FFFFFF",
            font=("Arial", 9, "normal"),
            padx=8,
            pady=4,
            borderwidth=1,
            relief="solid",
            highlightthickness=0
        )
        label.pack()

    def hide(self):
        tw = self.tooltip_window
        self.tooltip_window = None
        if tw:
            tw.destroy()
