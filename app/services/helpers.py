from decimal import Decimal, InvalidOperation
from typing import Any

from app.services.exceptions import ValidationError


FIELD_LABELS = {
    "cost_price": "Giá nhập",
    "customer_money": "Số tiền khách đưa",
    "min_quantity": "Tồn tối thiểu",
    "price": "Giá bán",
    "quantity": "Số lượng",
    "total_amount": "Tổng tiền",
    "total_spent": "Tổng chi tiêu",
    "value": "Giá trị",
}


def to_decimal(value: Any, field_name: str = "value") -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValidationError(f"{_field_label(field_name)} phải là số hợp lệ") from exc


def require_positive_int(value: Any, field_name: str = "quantity") -> int:
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{_field_label(field_name)} phải là số nguyên") from exc

    if number <= 0:
        raise ValidationError(f"{_field_label(field_name)} phải lớn hơn 0")
    return number


def require_non_negative_int(value: Any, field_name: str = "quantity") -> int:
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{_field_label(field_name)} phải là số nguyên") from exc

    if number < 0:
        raise ValidationError(f"{_field_label(field_name)} không được âm")
    return number


def _field_label(field_name: str) -> str:
    return FIELD_LABELS.get(field_name, field_name)
