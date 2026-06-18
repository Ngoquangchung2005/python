import re
from decimal import Decimal

from app.core.constants import CUSTOMER_STATUS_ACTIVE, CUSTOMER_STATUS_INACTIVE, POINT_AMOUNT_UNIT
from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.services.exceptions import ValidationError
from app.services.helpers import require_found, safe_to_decimal, search_or_list_all


class CustomerService:
    PHONE_PATTERN = re.compile(r"^\+?\d{9,15}$")
    VALID_STATUSES = {CUSTOMER_STATUS_ACTIVE, CUSTOMER_STATUS_INACTIVE}

    def __init__(self, customer_repository: CustomerRepository | None = None):
        self.customer_repository = customer_repository or CustomerRepository()

    def create_customer(self, phone: str, full_name: str = "", email: str = "") -> int:
        phone = self.validate_phone(phone)
        full_name = (full_name or "").strip()
        email = (email or "").strip()

        if self.customer_repository.find_by_phone(phone) is not None:
            raise ValidationError("Số điện thoại đã tồn tại")

        return self.customer_repository.create_customer(phone, full_name, email)

    def find_by_phone(self, phone: str) -> Customer | None:
        phone = self.validate_phone(phone)
        return self.customer_repository.find_by_phone(phone)

    def find_active_by_phone(self, phone: str) -> Customer | None:
        customer = self.find_by_phone(phone)
        if customer is None or customer.status != CUSTOMER_STATUS_ACTIVE:
            return None
        return customer

    def update_customer(
        self,
        customer_id: int,
        full_name: str,
        email: str,
        status: str = CUSTOMER_STATUS_ACTIVE,
    ) -> bool:
        if status not in self.VALID_STATUSES:
            raise ValidationError("Trạng thái hội viên không hợp lệ")

        require_found(
            self.customer_repository.get_customer_by_id(customer_id),
            "Không tìm thấy hội viên",
        )
        return self.customer_repository.update_customer(
            customer_id,
            (full_name or "").strip(),
            (email or "").strip(),
            status,
        )

    def deactivate_customer(self, customer_id: int) -> bool:
        customer = require_found(
            self.customer_repository.get_customer_by_id(customer_id),
            "Không tìm thấy hội viên",
        )
        return self.customer_repository.update_customer(
            customer_id,
            customer.full_name or "",
            customer.email or "",
            CUSTOMER_STATUS_INACTIVE,
        )

    def get_all_customers(self) -> list[Customer]:
        return self.customer_repository.get_all_customers()

    def get_recent_member_purchases(self, limit: int = 3) -> list[dict]:
        try:
            limit = int(limit or 3)
        except (TypeError, ValueError):
            limit = 3
        limit = min(max(limit, 1), 10)

        rows = self.customer_repository.get_recent_member_purchases(limit)
        return [
            {
                "invoice_id": row.get("invoice_id"),
                "invoice_code": row.get("invoice_code") or "",
                "customer_id": row.get("customer_id"),
                "customer_name": row.get("customer_name") or "Hội viên",
                "customer_phone": row.get("customer_phone") or "",
                "total_amount": safe_to_decimal(row.get("total_amount")),
                "payment_method": row.get("payment_method") or "",
                "created_at": row.get("created_at"),
                "earned_points": self._earned_points(row.get("total_amount")),
            }
            for row in rows
        ]

    def search_customers(self, keyword: str) -> list[Customer]:
        return search_or_list_all(
            keyword, self.get_all_customers, self.customer_repository.search_customers
        )

    def get_customer_by_id(self, customer_id: int) -> Customer:
        return require_found(
            self.customer_repository.get_customer_by_id(customer_id),
            "Không tìm thấy hội viên",
        )

    def validate_phone(self, phone: str) -> str:
        phone = (phone or "").strip().replace(" ", "")
        if not phone:
            raise ValidationError("Số điện thoại là bắt buộc")
        if not self.PHONE_PATTERN.match(phone):
            raise ValidationError("Số điện thoại không hợp lệ")
        return phone

    def _earned_points(self, total_amount) -> int:
        amount = safe_to_decimal(total_amount)
        if amount <= Decimal("0"):
            return 0
        return int(amount / Decimal(POINT_AMOUNT_UNIT))
