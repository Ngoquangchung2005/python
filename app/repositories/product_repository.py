from typing import Optional

from app.core.constants import PRODUCT_STATUS_ACTIVE, PRODUCT_STATUS_INACTIVE
from app.models.product import Product
from app.repositories.base_repository import BaseRepository, get_field


class ProductRepository(BaseRepository):
    @staticmethod
    def _map_product(row: dict) -> Product:
        return Product(
            id=row["id"],
            product_code=row["product_code"],
            name=row["name"],
            category_id=row.get("category_id"),
            cost_price=row["cost_price"],
            price=row["price"],
            quantity=row["quantity"],
            min_quantity=row["min_quantity"],
            image=row.get("image"),
            status=row["status"],
            created_at=row.get("created_at"),
        )

    def get_all(self) -> list[Product]:
        query = """
            SELECT id, product_code, name, category_id, cost_price, price,
                   quantity, min_quantity, image, status, created_at
            FROM products
            ORDER BY created_at DESC, id DESC
        """
        with self._cursor() as cursor:
            cursor.execute(query)
            return [self._map_product(row) for row in cursor.fetchall()]

    def get_active_products(self) -> list[Product]:
        query = """
            SELECT id, product_code, name, category_id, cost_price, price,
                   quantity, min_quantity, image, status, created_at
            FROM products
            WHERE status = %s
            ORDER BY name ASC
        """
        with self._cursor() as cursor:
            cursor.execute(query, (PRODUCT_STATUS_ACTIVE,))
            return [self._map_product(row) for row in cursor.fetchall()]

    def find_by_code(self, product_code: str) -> Optional[Product]:
        query = """
            SELECT id, product_code, name, category_id, cost_price, price,
                   quantity, min_quantity, image, status, created_at
            FROM products
            WHERE product_code = %s
            LIMIT 1
        """
        with self._cursor() as cursor:
            cursor.execute(query, (product_code,))
            row = cursor.fetchone()
            return self._map_product(row) if row else None

    def get_by_id(self, product_id: int) -> Optional[Product]:
        query = """
            SELECT id, product_code, name, category_id, cost_price, price,
                   quantity, min_quantity, image, status, created_at
            FROM products
            WHERE id = %s
            LIMIT 1
        """
        with self._cursor() as cursor:
            cursor.execute(query, (product_id,))
            row = cursor.fetchone()
            return self._map_product(row) if row else None

    def create(self, product: Product) -> int:
        query = """
            INSERT INTO products (
                product_code, name, category_id, cost_price, price,
                quantity, min_quantity, image, status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            get_field(product, "product_code"),
            get_field(product, "name"),
            get_field(product, "category_id"),
            get_field(product, "cost_price", 0),
            get_field(product, "price"),
            get_field(product, "quantity", 0),
            get_field(product, "min_quantity", 10),
            get_field(product, "image"),
            get_field(product, "status", PRODUCT_STATUS_ACTIVE),
        )
        with self._cursor() as cursor:
            cursor.execute(query, params)
            return cursor.lastrowid

    def update(self, product_id: int, product: Product) -> bool:
        query = """
            UPDATE products
            SET product_code = %s,
                name = %s,
                category_id = %s,
                cost_price = %s,
                price = %s,
                quantity = %s,
                min_quantity = %s,
                image = %s,
                status = %s
            WHERE id = %s
        """
        params = (
            get_field(product, "product_code"),
            get_field(product, "name"),
            get_field(product, "category_id"),
            get_field(product, "cost_price", 0),
            get_field(product, "price"),
            get_field(product, "quantity", 0),
            get_field(product, "min_quantity", 10),
            get_field(product, "image"),
            get_field(product, "status", PRODUCT_STATUS_ACTIVE),
            product_id,
        )
        with self._cursor() as cursor:
            cursor.execute(query, params)
            return cursor.rowcount > 0

    def deactivate(self, product_id: int) -> bool:
        return self.update_status(product_id, PRODUCT_STATUS_INACTIVE)

    def activate(self, product_id: int) -> bool:
        return self.update_status(product_id, PRODUCT_STATUS_ACTIVE)

    def update_status(self, product_id: int, status: str) -> bool:
        query = "UPDATE products SET status = %s WHERE id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (status, product_id))
            return cursor.rowcount > 0

    def update_quantity(self, product_id: int, new_quantity: int) -> bool:
        query = "UPDATE products SET quantity = %s WHERE id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (new_quantity, product_id))
            return cursor.rowcount > 0

    def search(self, keyword: str) -> list[Product]:
        query = """
            SELECT id, product_code, name, category_id, cost_price, price,
                   quantity, min_quantity, image, status, created_at
            FROM products
            WHERE product_code LIKE %s OR name LIKE %s
            ORDER BY created_at DESC, id DESC
        """
        search_value = f"%{keyword}%"
        with self._cursor() as cursor:
            cursor.execute(query, (search_value, search_value))
            return [self._map_product(row) for row in cursor.fetchall()]

    def get_low_stock_products(self) -> list[Product]:
        query = """
            SELECT id, product_code, name, category_id, cost_price, price,
                   quantity, min_quantity, image, status, created_at
            FROM products
            WHERE status = %s AND quantity <= min_quantity
            ORDER BY quantity ASC, name ASC
        """
        with self._cursor() as cursor:
            cursor.execute(query, (PRODUCT_STATUS_ACTIVE,))
            return [self._map_product(row) for row in cursor.fetchall()]

    def get_active_product_count(self) -> int:
        query = "SELECT COUNT(*) AS total FROM products WHERE status = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (PRODUCT_STATUS_ACTIVE,))
            row = cursor.fetchone()
            return int(row["total"]) if row else 0

    def has_invoice_details(self, product_id: int) -> bool:
        query = "SELECT COUNT(*) AS total FROM invoice_details WHERE product_id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (product_id,))
            row = cursor.fetchone()
            return bool(row and row["total"] > 0)
