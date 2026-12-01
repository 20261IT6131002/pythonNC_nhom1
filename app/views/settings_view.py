"""Màn cài đặt: quản lý tài khoản đăng nhập.

Chỉ Quản lý truy cập được màn này; menu đã lọc quyền ở ``main_window``.
"""
import tkinter as tk
from tkinter import messagebox, ttk

from app.models import user as user_model
from app.services import audit_service, auth_service
from app.services.auth_service import ROLES
from app.utils.validators import ValidationError, require_text
from app.views import theme, widgets
from app.views.base_frame import BaseFrame, make_title


USER_COLUMNS = [
    ("username", "Tên đăng nhập", 160),
    ("display_name", "Họ tên hiển thị", 220),
    ("role", "Vai trò", 120),
]


class SettingsView(BaseFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        make_title(self, "Cài đặt", "Quản lý tài khoản đăng nhập")
        self._build_users_section()

    def _build_users_section(self):
        section = ttk.LabelFrame(self, text="Tài khoản đăng nhập", padding=16)
        section.pack(fill="both", expand=True)

        ttk.Label(
            section,
            text=("Tạo tài khoản mới cho nhân viên hoặc quản lý khác. Mật khẩu "
                  "được băm PBKDF2, kể cả quản lý cũng không xem lại được."),
            style="Muted.TLabel", wraplength=640, justify="left",
        ).pack(anchor="w", pady=(0, 10))

        table = ttk.Frame(section)
        table.pack(fill="both", expand=True)

        self.user_tree = ttk.Treeview(
            table, columns=[column[0] for column in USER_COLUMNS],
            show="headings", height=6,
        )
        for key, title, width in USER_COLUMNS:
            self.user_tree.heading(key, text=title)
            self.user_tree.column(key, width=width, anchor="w")

        scroll = ttk.Scrollbar(table, orient="vertical",
                               command=self.user_tree.yview)
        self.user_tree.configure(yscrollcommand=scroll.set)
        self.user_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        widgets.add_grid_lines(self.user_tree, stretch_column="display_name")
        theme.configure_stripes(self.user_tree)

        ttk.Button(section, text="Tạo tài khoản mới", style="Accent.TButton",
                   command=self.create_user).pack(anchor="w", pady=(10, 0))

    def on_show(self):
        self._reload_users()

    def _reload_users(self):
        self.user_tree.delete(*self.user_tree.get_children())
        for user in user_model.list_all():
            self.user_tree.insert(
                "", "end", iid=user["username"],
                values=(user["username"], user.get("display_name", ""),
                        ROLES.get(user.get("role"), user.get("role", ""))),
            )
        theme.stripe_rows(self.user_tree)

    def create_user(self):
        dialog = CreateUserDialog(self)
        self.wait_window(dialog)
        if dialog.created_username:
            audit_service.log("Tạo tài khoản", f"{dialog.created_username} "
                              f"({ROLES.get(dialog.created_role, '')})")
            widgets.toast(self, f"Đã tạo tài khoản \"{dialog.created_username}\"")
            self._reload_users()


class CreateUserDialog(tk.Toplevel):
    """Hộp thoại tạo tài khoản mới cho nhân viên hoặc quản lý."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Tạo tài khoản mới")
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.configure(background=theme.BG)
        self.created_username = None
        self.created_role = None

        body = ttk.Frame(self, padding=18)
        body.pack(fill="both", expand=True)

        self.fields = {}
        for key, label in [
            ("username", "Tên đăng nhập"),
            ("display_name", "Họ tên hiển thị"),
            ("password", "Mật khẩu"),
        ]:
            ttk.Label(body, text=label).pack(anchor="w", pady=(4, 0))
            entry = ttk.Entry(body, width=32,
                              show="*" if key == "password" else "")
            entry.pack(fill="x")
            self.fields[key] = entry

        ttk.Label(body, text="Vai trò").pack(anchor="w", pady=(4, 0))
        self.role_box = ttk.Combobox(body, width=29, state="readonly",
                                     values=list(ROLES.values()))
        self.role_box.set(ROLES["staff"])
        self.role_box.pack(fill="x", pady=(0, 10))

        buttons = ttk.Frame(body)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Tạo tài khoản", style="Accent.TButton",
                   command=self._save).pack(side="left", expand=True,
                                            fill="x", padx=(0, 4))
        ttk.Button(buttons, text="Hủy", command=self.destroy).pack(
            side="left", expand=True, fill="x")

        self.bind("<Escape>", lambda event: self.destroy())
        self.fields["username"].focus_set()
        self.grab_set()

    def _save(self):
        try:
            username = require_text(self.fields["username"].get(),
                                    "Tên đăng nhập", max_len=40)
            display_name = require_text(self.fields["display_name"].get(),
                                        "Họ tên hiển thị")
            password = self.fields["password"].get()
            if len(password) < 4:
                raise ValidationError("Mật khẩu phải có ít nhất 4 ký tự.")
        except ValidationError as exc:
            messagebox.showwarning("Dữ liệu không hợp lệ", str(exc), parent=self)
            return

        role = next((key for key, value in ROLES.items()
                     if value == self.role_box.get()), "staff")
        try:
            auth_service.create_user(username, password, display_name, role)
        except ValueError as exc:
            messagebox.showwarning("Không tạo được", str(exc), parent=self)
            return

        self.created_username = username.strip().lower()
        self.created_role = role
        self.destroy()
