from __future__ import annotations

from app.controllers.base_controller import BaseController, ControllerResponse
from app.core.constants import CUSTOMER_STATUS_ACTIVE
from app.services.customer_service import CustomerService


class CustomerController(BaseController):
    def __init__(self, customer_service: CustomerService | None = None):
        self.customer_service = customer_service or CustomerService()

    def get_all(self) -> ControllerResponse:
        return self._handle(self.customer_service.get_all_customers)

    def get_recent_purchases(self, limit: int = 3) -> ControllerResponse:
        return self._handle(lambda: self.customer_service.get_recent_member_purchases(limit))

    def create(
        self,
        phone: str,
        full_name: str = "",
        email: str = "",
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.customer_service.create_customer(phone, full_name, email),
            "Đã tạo hội viên",
        )

    def find_by_phone(self, phone: str) -> ControllerResponse:
        return self._handle(lambda: self.customer_service.find_by_phone(phone))

    def find_active_by_phone(self, phone: str) -> ControllerResponse:
        return self._handle(lambda: self.customer_service.find_active_by_phone(phone))

    def update(
        self,
        customer_id: int,
        full_name: str,
        email: str,
        status: str = CUSTOMER_STATUS_ACTIVE,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.customer_service.update_customer(
                customer_id,
                full_name,
                email,
                status,
            ),
            "Đã cập nhật hội viên",
        )

    def deactivate(self, customer_id: int) -> ControllerResponse:
        return self._handle(
            lambda: self.customer_service.deactivate_customer(customer_id),
            "Đã ngừng hoạt động hội viên",
        )

    def search(self, keyword: str) -> ControllerResponse:
        return self._handle(lambda: self.customer_service.search_customers(keyword))

    def get_by_id(self, customer_id: int) -> ControllerResponse:
        return self._handle(lambda: self.customer_service.get_customer_by_id(customer_id))
