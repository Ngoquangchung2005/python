from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from app.services.helpers import safe_to_decimal


def decimal_or_zero(value: Any) -> Decimal:
    """Convert *value* to Decimal, returning ``Decimal("0")`` on failure.

    This is an alias for :func:`app.services.helpers.safe_to_decimal`.
    Kept for backward-compatibility with existing callers.
    """
    return safe_to_decimal(value)


def format_currency_vnd(value: Any) -> str:
    amount = decimal_or_zero(value)
    rounded = int(amount.quantize(Decimal("1")))
    return f"{rounded:,.0f} VND".replace(",", ".")


def format_number(value: Any) -> str:
    try:
        return f"{int(value):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "0"


def format_datetime(value: Any, fmt: str = "%d/%m/%Y %H:%M:%S") -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime(fmt)
    if isinstance(value, date):
        return value.strftime("%d/%m/%Y")
    return str(value)


PAYMENT_METHOD_LABELS = {
    "cash": "Tiền mặt",
    "bank_transfer": "Chuyển khoản",
    "card": "Thẻ",
}


def format_payment_method(payment_method: str) -> str:
    return PAYMENT_METHOD_LABELS.get(str(payment_method or ""), str(payment_method or ""))


def format_rank(rank_level: str) -> str:
    labels = {
        "bronze": "Bronze",
        "silver": "Silver",
        "gold": "Gold",
        "diamond": "Diamond",
    }
    return labels.get(rank_level, rank_level)


INVOICE_STATUS_LABELS = {
    "paid": "Hoàn tất",
    "completed": "Hoàn tất",
    "pending": "Chờ thanh toán",
}

ENTITY_STATUS_LABELS = {
    "active": "Đang hoạt động",
    "inactive": "Ngừng hoạt động",
}


def format_status(status: str) -> str:
    return ENTITY_STATUS_LABELS.get(status, status)


def format_invoice_status(status: str) -> str:
    return INVOICE_STATUS_LABELS.get(str(status or ""), str(status or ""))
