from decimal import Decimal, InvalidOperation
from typing import Any, Callable, TypeVar

from app.services.exceptions import NotFoundError, ValidationError


T = TypeVar("T")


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


def safe_to_decimal(value: Any) -> Decimal:
    """Convert *value* to Decimal, returning ``Decimal("0")`` on failure."""
    try:
        return Decimal(str(value or 0))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0")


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


def validate_required_string(
    value: Any,
    field_label: str,
    max_length: int | None = None,
) -> str:
    """Strip and validate a non-empty string field.

    Raises ``ValidationError`` when the value is blank or exceeds *max_length*.
    """
    cleaned = (str(value) if value is not None else "").strip()
    if not cleaned:
        raise ValidationError(f"{field_label} là bắt buộc")
    if max_length is not None and len(cleaned) > max_length:
        raise ValidationError(f"{field_label} quá dài")
    return cleaned


def require_found(
    entity: T | None,
    error_message: str = "Không tìm thấy đối tượng",
) -> T:
    """Return *entity* or raise ``NotFoundError`` if it is ``None``."""
    if entity is None:
        raise NotFoundError(error_message)
    return entity


def search_or_list_all(
    keyword: str,
    list_all_fn: Callable[[], list[T]],
    search_fn: Callable[[str], list[T]],
) -> list[T]:
    """Return all items when *keyword* is blank, otherwise delegate to *search_fn*."""
    keyword = (keyword or "").strip()
    if not keyword:
        return list_all_fn()
    return search_fn(keyword)


def _field_label(field_name: str) -> str:
    return FIELD_LABELS.get(field_name, field_name)
