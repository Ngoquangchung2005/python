from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any


def decimal_or_zero(value: Any) -> Decimal:
    if value in (None, ""):
        return Decimal("0")
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0")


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


def format_payment_method(payment_method: str) -> str:
    labels = {
        "cash": "Tien mat",
        "bank_transfer": "Chuyen khoan",
        "card": "The",
    }
    return labels.get(payment_method, payment_method)


def format_rank(rank_level: str) -> str:
    labels = {
        "bronze": "Bronze",
        "silver": "Silver",
        "gold": "Gold",
        "diamond": "Diamond",
    }
    return labels.get(rank_level, rank_level)


def format_status(status: str) -> str:
    labels = {
        "active": "Dang hoat dong",
        "inactive": "Ngung hoat dong",
    }
    return labels.get(status, status)
