from __future__ import annotations

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.category_service import CategoryService


class CategoryController(BaseController):
    def __init__(self, category_service: CategoryService | None = None):
        self.category_service = category_service or CategoryService()

    def get_all(self) -> ControllerResponse:
        return self._handle(self.category_service.get_all_categories)

    def create(self, name: str) -> ControllerResponse:
        return self._handle(
            lambda: self.category_service.create_category(name),
            "Đã thêm danh mục",
        )

    def update(self, category_id: int, name: str) -> ControllerResponse:
        return self._handle(
            lambda: self.category_service.update_category(category_id, name),
            "Đã cập nhật danh mục",
        )

    def delete(self, category_id: int) -> ControllerResponse:
        return self._handle(
            lambda: self.category_service.delete_category(category_id),
            "Đã xóa danh mục",
        )

    def search(self, keyword: str) -> ControllerResponse:
        return self._handle(lambda: self.category_service.search_categories(keyword))
