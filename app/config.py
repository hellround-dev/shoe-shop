import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # Режим собранного EXE: внешние данные лежат рядом с исполняемым файлом
    APP_DIR = Path(sys.executable).resolve().parent
    # Упакованные ресурсы внутри _internal
    BUNDLE_DIR = Path(__file__).resolve().parent.parent
else:
    # Режим запуска из исходников (python main.py)
    APP_DIR = Path(__file__).resolve().parent.parent
    BUNDLE_DIR = APP_DIR

DB_PATH = APP_DIR / "database" / "shoe_store.db"
RESOURCES_DIR = BUNDLE_DIR / "resources"

APP_TITLE = "Магазин обуви"
WINDOW_SIZE = "950x620"
MIN_WINDOW_SIZE = (850, 550)
