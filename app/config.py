"""Cau hinh ung dung, doc tu file .env."""
from pathlib import Path

from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "techstore")

ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
FONTS_DIR = ASSETS_DIR / "fonts"
EXPORTS_DIR = BASE_DIR / "exports"

APP_TITLE = "TechStore — Quản lý bán hàng công nghệ"
WINDOW_SIZE = "1280x760"

# Font Unicode dung cho reportlab va matplotlib (tieng Viet co dau)
FONT_REGULAR = FONTS_DIR / "DejaVuSans.ttf"
FONT_BOLD = FONTS_DIR / "DejaVuSans-Bold.ttf"

