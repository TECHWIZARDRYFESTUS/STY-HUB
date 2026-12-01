
import os
from dotenv import load_dotenv

load_dotenv()

# BUSINESS SETTINGS
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "Stationary Hub")
CURRENCY = os.getenv("CURRENCY", "ZMW")

# OPENAI SETTINGS
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

# DATABASE SETTINGS
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./printbiz.db")

# FILE STORAGE
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")

# SESSION SECURITY
SESSION_SECRET = os.getenv("SESSION_SECRET", "").strip()

SESSION_COOKIE_SECURE = (
    os.getenv("SESSION_COOKIE_SECURE", "false").strip().lower() == "true"
)

SESSION_TTL_SECONDS = int(
    os.getenv("SESSION_TTL_SECONDS", "28800")
)

# ADMIN SETTINGS
ADMIN_RESET_TOKEN = os.getenv("ADMIN_RESET_TOKEN", "")

INITIAL_ADMIN_EMAIL = os.getenv(
    "INITIAL_ADMIN_EMAIL", ""
).strip().lower()

INITIAL_ADMIN_PASSWORD = os.getenv(
    "INITIAL_ADMIN_PASSWORD", ""
)

# WHATSAPP SETTINGS
WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN", "")

WHATSAPP_PHONE_NUMBER_ID = os.getenv(
    "WHATSAPP_PHONE_NUMBER_ID", ""
)

WHATSAPP_API_VERSION = os.getenv("WHATSAPP_API_VERSION", "")

WHATSAPP_TEMPLATE_NAME = os.getenv(
    "WHATSAPP_TEMPLATE_NAME",
    "printbiz_job_completed"
)

WHATSAPP_TEMPLATE_LANGUAGE = os.getenv(
    "WHATSAPP_TEMPLATE_LANGUAGE",
    "en"
)
