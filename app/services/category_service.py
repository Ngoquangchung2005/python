from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.services.exceptions import NotFoundError, ValidationError


class CategoryService:
    def __init__(self, category_repository: CategoryRepository | None = None):
        self.category_repository = category_repository or CategoryRepository()

    def get_all_categories(self) -> list[Category]:
        return self.category_repository.get_all()

    def create_category(self, name: str) -> int:
        name = self._validate_name(name)
        self._ensure_name_not_exists(name)
        return self.category_repository.create(name)

    def update_category(self, category_id: int, name: str) -> bool:
        name = self._validate_name(name)
        category = self.category_repository.get_by_id(category_id)
        if category is None:
            raise NotFoundError("Không tìm thấy danh mục")

        self._ensure_name_not_exists(name, exclude_id=category_id)
        return self.category_repository.update(category_id, name)

    def delete_category(self, category_id: int) -> bool:
        category = self.category_repository.get_by_id(category_id)
        if category is None:
            raise NotFoundError("Không tìm thấy danh mục")

        if self.category_repository.has_products(category_id):
            raise ValidationError("Không thể xóa danh mục đang có sản phẩm")

        return self.category_repository.delete(category_id)

    def search_categories(self, keyword: str) -> list[Category]:
        keyword = (keyword or "").strip()
        if not keyword:
            return self.get_all_categories()
        return self.category_repository.search(keyword)

    def _validate_name(self, name: str) -> str:
        name = (name or "").strip()
        if not name:
            raise ValidationError("Tên danh mục là bắt buộc")
        if len(name) > 255:
            raise ValidationError("Tên danh mục quá dài")
        return name

    def _ensure_name_not_exists(
        self,
        name: str,
        exclude_id: int | None = None,
    ) -> None:
        for category in self.category_repository.search(name):
            if category.name.casefold() == name.casefold() and category.id != exclude_id:
                raise ValidationError("Tên danh mục đã tồn tại")
