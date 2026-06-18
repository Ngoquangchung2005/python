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
        return self._fetch_all(query, mapper=self._map_category)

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
        return self._fetch_all(query, (f"%{keyword}%",), self._map_category)

    def get_by_id(self, category_id: int) -> Optional[Category]:
        query = """
            SELECT id, name, created_at
            FROM categories
            WHERE id = %s
            LIMIT 1
        """
        return self._fetch_one(query, (category_id,), self._map_category)

    def has_products(self, category_id: int) -> bool:
        return self._count(
            "SELECT COUNT(*) AS total FROM products WHERE category_id = %s",
            (category_id,),
        ) > 0
