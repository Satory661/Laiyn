import os

from pathlib import Path
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]


def load_config():
    load_dotenv(ROOT_DIR / ".env")

    return (
        os.environ["BOT_TOKEN"],
        int(os.environ["OWNER_ID"])
    )


def get_timezone():
    return ZoneInfo(os.getenv("TIMEZONE", "Asia/Almaty"))


def get_model():
    return os.environ["LLM_MODEL"]


def memory_enabled():
    return os.getenv("LLM_USE_MEMORY") == "1"


def history_enabled():
    return os.getenv("LLM_USE_HISTORY") == "1"
