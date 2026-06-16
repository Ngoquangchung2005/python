from __future__ import annotations

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.stock_service import StockService


class StockController(BaseController):
    def __init__(self, stock_service: StockService | None = None):
        self.stock_service = stock_service or StockService()

    def import_stock(
        self,
        product_id: int,
        quantity: int,
        note: str = "",
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.stock_service.import_stock(product_id, quantity, note),
            "Đã nhập kho",
        )

    def export_stock(
        self,
        product_id: int,
        quantity: int,
        note: str = "",
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.stock_service.export_stock(product_id, quantity, note),
            "Đã xuất kho",
        )

    def get_stock_logs(self) -> ControllerResponse:
        return self._handle(self.stock_service.get_stock_logs)

    def get_logs_by_product(self, product_id: int) -> ControllerResponse:
        return self._handle(lambda: self.stock_service.get_logs_by_product(product_id))

    def get_low_stock_products(self) -> ControllerResponse:
        return self._handle(self.stock_service.get_low_stock_products)
