import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / '.env'

if load_dotenv and ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)

OWNER_EMAIL = os.getenv('OWNER_EMAIL', '')
OWNER_PASSWORD = os.getenv('OWNER_PASSWORD', '')


def reload_email_credentials():
    """Reload email credentials from the .env file at runtime."""
    if load_dotenv and ENV_PATH.exists():
        load_dotenv(dotenv_path=ENV_PATH, override=True)
    return os.getenv('OWNER_EMAIL', ''), os.getenv('OWNER_PASSWORD', '')
