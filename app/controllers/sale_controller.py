from __future__ import annotations

from typing import Any

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.customer_service import CustomerService
from app.services.sale_service import SaleService
from app.utils.qr_scanner import scan_code_from_camera


class SaleController(BaseController):
    def __init__(
        self,
        sale_service: SaleService | None = None,
        customer_service: CustomerService | None = None,
    ):
        self.sale_service = sale_service or SaleService()
        self.customer_service = customer_service or CustomerService()

    def add_product_to_cart(
        self,
        cart_items: list[dict[str, Any]] | None,
        product_code: str,
        quantity: int = 1,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.add_product_to_cart(
                cart_items,
                product_code,
                quantity,
            )
        )

    def update_cart_quantity(
        self,
        cart_items: list[dict[str, Any]],
        product_code: str,
        quantity: int,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.update_cart_quantity(
                cart_items,
                product_code,
                quantity,
            )
        )

    def remove_from_cart(
        self,
        cart_items: list[dict[str, Any]],
        product_code: str,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.remove_from_cart(cart_items, product_code)
        )

    def calculate_total(self, cart_items: list[dict[str, Any]]) -> ControllerResponse:
        return self._handle(lambda: self.sale_service.calculate_total(cart_items))

    def calculate_checkout_summary(
        self,
        cart_items: list[dict[str, Any]],
        customer_id: int | None = None,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.calculate_checkout_summary(cart_items, customer_id)
        )

    def generate_invoice_code(self) -> ControllerResponse:
        return self._handle(lambda: self.sale_service.generate_invoice_code())

    def checkout(
        self,
        cart_items: list[dict[str, Any]],
        user_id: int,
        customer_id: int | None,
        customer_money,
        payment_method: str,
        invoice_code: str | None = None,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.checkout(
                cart_items,
                user_id,
                customer_id,
                customer_money,
                payment_method,
                invoice_code=invoice_code,
            ),
            "Thanh toán thành công",
        )

    def create_pending_invoice(
        self,
        cart_items: list[dict[str, Any]],
        user_id: int,
        customer_id: int | None,
        payment_method: str,
        invoice_code: str | None = None,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.create_pending_invoice(
                cart_items,
                user_id,
                customer_id,
                payment_method,
                invoice_code=invoice_code,
            ),
            "Da tao phieu tam tinh",
        )

    def list_pending_invoices(self, limit: int = 30) -> ControllerResponse:
        return self._handle(lambda: self.sale_service.list_pending_invoices(limit))

    def complete_pending_invoice(self, invoice_id: int) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.complete_pending_invoice(invoice_id),
            "Da hoan tat hoa don cho",
        )

    def complete_matching_pending_invoices(self) -> ControllerResponse:
        return self._handle(lambda: self.sale_service.complete_matching_pending_invoices())

    def reprint_pending_invoice(self, invoice_id: int) -> ControllerResponse:
        return self._handle(
            lambda: self.sale_service.reprint_pending_invoice(invoice_id),
            "Da in lai phieu tam tinh",
        )

    def find_customer_by_phone(self, phone: str) -> ControllerResponse:
        return self._handle(lambda: self.customer_service.find_active_by_phone(phone))

    def quick_create_customer(
        self,
        phone: str,
        full_name: str,
        email: str = "",
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.customer_service.create_customer(phone, full_name, email),
            "Đã tạo hội viên",
        )

    def scan_code(self) -> ControllerResponse:
        code = scan_code_from_camera()
        if not code:
            return self._failure("Không quét được mã barcode hoặc QR")
        return self._success(code)
