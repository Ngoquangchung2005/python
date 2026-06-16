from __future__ import annotations

from typing import Any

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.product_service import ProductService
from app.utils.qr_scanner import scan_code_from_camera


class ProductController(BaseController):
    def __init__(self, product_service: ProductService | None = None):
        self.product_service = product_service or ProductService()

    def get_all(self) -> ControllerResponse:
        return self._handle(self.product_service.get_all_products)

    def get_active_products(self) -> ControllerResponse:
        return self._handle(self.product_service.get_active_products)

    def get_by_code(self, product_code: str) -> ControllerResponse:
        return self._handle(lambda: self.product_service.get_product_by_code(product_code))

    def create(self, product_data: dict[str, Any]) -> ControllerResponse:
        return self._handle(
            lambda: self.product_service.create_product(product_data),
            "Đã thêm sản phẩm",
        )

    def update(self, product_id: int, product_data: dict[str, Any]) -> ControllerResponse:
        return self._handle(
            lambda: self.product_service.update_product(product_id, product_data),
            "Đã cập nhật sản phẩm",
        )

    def deactivate(self, product_id: int) -> ControllerResponse:
        return self._handle(
            lambda: self.product_service.deactivate_product(product_id),
            "Đã ẩn sản phẩm",
        )

    def activate(self, product_id: int) -> ControllerResponse:
        return self._handle(
            lambda: self.product_service.activate_product(product_id),
            "Đã hiển thị lại sản phẩm",
        )

    def search(self, keyword: str) -> ControllerResponse:
        return self._handle(lambda: self.product_service.search_products(keyword))

    def get_low_stock_products(self) -> ControllerResponse:
        return self._handle(self.product_service.get_low_stock_products)

    def scan_code(self) -> ControllerResponse:
        code = scan_code_from_camera()
        if not code:
            return self._failure("Không quét được mã barcode hoặc QR")
        return self._success(code)
