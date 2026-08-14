import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def _split_origins(raw: str) -> list[str]:
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
ALLOWED_ORIGINS = _split_origins(
    os.environ.get("ALLOWED_ORIGINS", "http://localhost,http://127.0.0.1")
)
ALLOW_INSECURE_DEV = os.environ.get("ALLOW_INSECURE_DEV", "false").lower() == "true"
DB_PATH = os.environ.get("DB_PATH", str(Path(__file__).resolve().parents[1] / "orders.db"))

MAX_ITEM_QTY = 20
ORDER_HISTORY_LIMIT = 50
TELEGRAM_API_TIMEOUT_SECONDS = 5.0
