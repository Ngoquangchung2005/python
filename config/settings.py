import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def _get_int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


_load_env_file(BASE_DIR / ".env")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "supermarket_pos")
DB_PORT = _get_int_env("DB_PORT", 3306)

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = _get_int_env("SMTP_PORT", 587)
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", SMTP_USERNAME)
SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "SuperPOS")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_APP_NAME = os.getenv("OPENROUTER_APP_NAME", "Mini Supermarket POS")
OPENROUTER_SITE_URL = os.getenv("OPENROUTER_SITE_URL", "")
OPENROUTER_TIMEOUT_SECONDS = _get_int_env("OPENROUTER_TIMEOUT_SECONDS", 30)
OPENROUTER_MAX_TOKENS = _get_int_env("OPENROUTER_MAX_TOKENS", 350)
AI_ASSISTANT_CACHE_SECONDS = _get_int_env("AI_ASSISTANT_CACHE_SECONDS", 20)
AI_ASSISTANT_LOCAL_FIRST = os.getenv("AI_ASSISTANT_LOCAL_FIRST", "1").strip().lower() in {"1", "true", "yes", "on"}

PAYMENT_BANK_CODE = os.getenv("PAYMENT_BANK_CODE", "VCB")
PAYMENT_BANK_NAME = os.getenv("PAYMENT_BANK_NAME", "Vietcombank")
PAYMENT_ACCOUNT_NUMBER = os.getenv("PAYMENT_ACCOUNT_NUMBER", "1234567890")
PAYMENT_ACCOUNT_NAME = os.getenv("PAYMENT_ACCOUNT_NAME", "SuperPOS")
PAYMENT_TRANSFER_CONTENT_PREFIX = os.getenv("PAYMENT_TRANSFER_CONTENT_PREFIX", "SuperPOS")
PAYMENT_QR_TEMPLATE = os.getenv("PAYMENT_QR_TEMPLATE", "compact2")
PAYMENT_QR_IMAGE_TIMEOUT_SECONDS = _get_int_env("PAYMENT_QR_IMAGE_TIMEOUT_SECONDS", 4)
SEPAY_WEBHOOK_ENABLED = os.getenv("SEPAY_WEBHOOK_ENABLED", "0").strip().lower() in {"1", "true", "yes", "on"}
SEPAY_WEBHOOK_HOST = os.getenv("SEPAY_WEBHOOK_HOST", "127.0.0.1")
SEPAY_WEBHOOK_PORT = _get_int_env("SEPAY_WEBHOOK_PORT", 8765)
SEPAY_WEBHOOK_PATH = os.getenv("SEPAY_WEBHOOK_PATH", "/sepay/webhook")
SEPAY_WEBHOOK_API_KEY = os.getenv("SEPAY_WEBHOOK_API_KEY", "")
SEPAY_TRANSACTION_LOG = os.getenv("SEPAY_TRANSACTION_LOG", "storage/sepay_transactions.jsonl")

STORAGE_INVOICE_DIR = os.getenv("STORAGE_INVOICE_DIR", "storage/invoices")
STORAGE_QRCODE_DIR = os.getenv("STORAGE_QRCODE_DIR", "storage/qrcodes")
STORAGE_REPORT_DIR = os.getenv("STORAGE_REPORT_DIR", "storage/reports")
STORAGE_PRODUCT_IMAGE_DIR = os.getenv(
    "STORAGE_PRODUCT_IMAGE_DIR",
    "storage/product_images",
)


def resolve_path(relative_path: str) -> Path:
    return BASE_DIR / relative_path


def ensure_storage_dirs() -> None:
    for relative_path in (
        STORAGE_INVOICE_DIR,
        STORAGE_QRCODE_DIR,
        STORAGE_REPORT_DIR,
        STORAGE_PRODUCT_IMAGE_DIR,
    ):
        resolve_path(relative_path).mkdir(parents=True, exist_ok=True)
