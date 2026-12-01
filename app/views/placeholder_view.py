"""Man hinh tam thoi cho cac chuc nang chua lam (giai doan 3, 4, 5, 6)."""
from tkinter import ttk

from app.views.base_frame import BaseFrame, make_title


class PlaceholderView(BaseFrame):
    def __init__(self, parent, app, title: str, todo: str):
        super().__init__(parent, app)
        make_title(self, title)
        ttk.Label(self, text="Chuc nang nay chua duoc xay dung.",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(20, 8))
        ttk.Label(self, text=todo, justify="left",
                  font=("Consolas", 10)).pack(anchor="w")
