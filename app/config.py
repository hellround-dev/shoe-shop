from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "shoe_store.db"
RESOURCES_DIR = BASE_DIR / "resources"

APP_TITLE = "Магазин обуви «Чудо Обувь»"
WINDOW_SIZE = "950x620"
MIN_WINDOW_SIZE = (850, 550)
