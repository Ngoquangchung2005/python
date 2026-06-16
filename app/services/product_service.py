from decimal import Decimal
from typing import Any

from app.core.constants import PRODUCT_STATUS_ACTIVE, PRODUCT_STATUS_INACTIVE
from app.models.product import Product
from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.services.exceptions import NotFoundError, ValidationError
from app.services.helpers import require_non_negative_int, to_decimal


class ProductService:
    VALID_STATUSES = {PRODUCT_STATUS_ACTIVE, PRODUCT_STATUS_INACTIVE}

    def __init__(
        self,
        product_repository: ProductRepository | None = None,
        category_repository: CategoryRepository | None = None,
    ):
        self.product_repository = product_repository or ProductRepository()
        self.category_repository = category_repository or CategoryRepository()

    def get_all_products(self) -> list[Product]:
        return self.product_repository.get_all()

    def get_active_products(self) -> list[Product]:
        return self.product_repository.get_active_products()

    def get_product_by_code(self, product_code: str) -> Product:
        product_code = self._validate_product_code(product_code)
        product = self.product_repository.find_by_code(product_code)
        if product is None:
            raise NotFoundError("Không tìm thấy sản phẩm")
        return product

    def create_product(self, product_data: Product | dict[str, Any]) -> int:
        product = self._build_product(product_data)
        self._ensure_code_not_exists(product.product_code)
        self._ensure_category_exists(product.category_id)
        return self.product_repository.create(product)

    def update_product(self, product_id: int, product_data: Product | dict[str, Any]) -> bool:
        current = self.product_repository.get_by_id(product_id)
        if current is None:
            raise NotFoundError("Không tìm thấy sản phẩm")

        product = self._build_product(product_data)
        self._ensure_code_not_exists(product.product_code, exclude_id=product_id)
        self._ensure_category_exists(product.category_id)
        return self.product_repository.update(product_id, product)

    def deactivate_product(self, product_id: int) -> bool:
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError("Không tìm thấy sản phẩm")
        return self.product_repository.deactivate(product_id)

    def activate_product(self, product_id: int) -> bool:
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError("Không tìm thấy sản phẩm")
        return self.product_repository.activate(product_id)

    def search_products(self, keyword: str) -> list[Product]:
        keyword = (keyword or "").strip()
        if not keyword:
            return self.get_all_products()
        return self.product_repository.search(keyword)

    def get_low_stock_products(self) -> list[Product]:
        return self.product_repository.get_low_stock_products()

    def _build_product(self, data: Product | dict[str, Any]) -> Product:
        if isinstance(data, Product):
            source = data.__dict__
        else:
            source = data

        product_code = self._validate_product_code(source.get("product_code", ""))
        name = (source.get("name") or "").strip()
        if not name:
            raise ValidationError("Tên sản phẩm là bắt buộc")

        cost_price = to_decimal(source.get("cost_price", 0), "cost_price")
        price = to_decimal(source.get("price"), "price")
        if cost_price < Decimal("0"):
            raise ValidationError("Giá nhập không được âm")
        if price <= Decimal("0"):
            raise ValidationError("Giá bán phải lớn hơn 0")

        quantity = require_non_negative_int(source.get("quantity", 0), "quantity")
        min_quantity = require_non_negative_int(
            source.get("min_quantity", 10),
            "min_quantity",
        )

        category_id = source.get("category_id")
        category_id = int(category_id) if category_id not in (None, "") else None

        status = source.get("status") or PRODUCT_STATUS_ACTIVE
        if status not in self.VALID_STATUSES:
            raise ValidationError("Trạng thái sản phẩm không hợp lệ")

        return Product(
            id=source.get("id"),
            product_code=product_code,
            name=name,
            category_id=category_id,
            cost_price=cost_price,
            price=price,
            quantity=quantity,
            min_quantity=min_quantity,
            image=source.get("image"),
            status=status,
            created_at=source.get("created_at"),
        )

    def _validate_product_code(self, product_code: str) -> str:
        product_code = (product_code or "").strip()
        if not product_code:
            raise ValidationError("Mã sản phẩm là bắt buộc")
        if len(product_code) > 100:
            raise ValidationError("Mã sản phẩm quá dài")
        return product_code

    def _ensure_code_not_exists(
        self,
        product_code: str,
        exclude_id: int | None = None,
    ) -> None:
        existing = self.product_repository.find_by_code(product_code)
        if existing is not None and existing.id != exclude_id:
            raise ValidationError("Mã sản phẩm đã tồn tại")

    def _ensure_category_exists(self, category_id: int | None) -> None:
        if category_id is None:
            return
        if self.category_repository.get_by_id(category_id) is None:
            raise ValidationError("Danh mục không tồn tại")
