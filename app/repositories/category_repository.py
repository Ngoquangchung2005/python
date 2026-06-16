from typing import Optional

from app.models.category import Category
from app.repositories.base_repository import BaseRepository


class CategoryRepository(BaseRepository):
    @staticmethod
    def _map_category(row: dict) -> Category:
        return Category(
            id=row["id"],
            name=row["name"],
            created_at=row.get("created_at"),
        )

    def get_all(self) -> list[Category]:
        query = """
            SELECT id, name, created_at
            FROM categories
            ORDER BY name ASC
        """
        with self._cursor() as cursor:
            cursor.execute(query)
            return [self._map_category(row) for row in cursor.fetchall()]

    def create(self, name: str) -> int:
        query = "INSERT INTO categories (name) VALUES (%s)"
        with self._cursor() as cursor:
            cursor.execute(query, (name,))
            return cursor.lastrowid

    def update(self, category_id: int, name: str) -> bool:
        query = "UPDATE categories SET name = %s WHERE id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (name, category_id))
            return cursor.rowcount > 0

    def delete(self, category_id: int) -> bool:
        query = "DELETE FROM categories WHERE id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (category_id,))
            return cursor.rowcount > 0

    def search(self, keyword: str) -> list[Category]:
        query = """
            SELECT id, name, created_at
            FROM categories
            WHERE name LIKE %s
            ORDER BY name ASC
        """
        with self._cursor() as cursor:
            cursor.execute(query, (f"%{keyword}%",))
            return [self._map_category(row) for row in cursor.fetchall()]

    def get_by_id(self, category_id: int) -> Optional[Category]:
        query = """
            SELECT id, name, created_at
            FROM categories
            WHERE id = %s
            LIMIT 1
        """
        with self._cursor() as cursor:
            cursor.execute(query, (category_id,))
            row = cursor.fetchone()
            return self._map_category(row) if row else None

    def has_products(self, category_id: int) -> bool:
        query = "SELECT COUNT(*) AS total FROM products WHERE category_id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (category_id,))
            row = cursor.fetchone()
            return bool(row and row["total"] > 0)
