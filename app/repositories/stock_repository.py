from app.models.stock_log import StockLog
from app.repositories.base_repository import BaseRepository


class StockRepository(BaseRepository):
    @staticmethod
    def _map_stock_log(row: dict) -> StockLog:
        return StockLog(
            id=row["id"],
            product_id=row.get("product_id"),
            type=row["type"],
            quantity=row["quantity"],
            note=row.get("note"),
            created_at=row.get("created_at"),
        )

    def create_stock_log(
        self,
        product_id: int,
        type: str,
        quantity: int,
        note: str = "",
    ) -> int:
        query = """
            INSERT INTO stock_logs (product_id, type, quantity, note)
            VALUES (%s, %s, %s, %s)
        """
        with self._cursor() as cursor:
            cursor.execute(query, (product_id, type, quantity, note))
            return cursor.lastrowid

    def get_stock_logs(self) -> list[StockLog]:
        query = """
            SELECT id, product_id, type, quantity, note, created_at
            FROM stock_logs
            ORDER BY created_at DESC, id DESC
        """
        with self._cursor() as cursor:
            cursor.execute(query)
            return [self._map_stock_log(row) for row in cursor.fetchall()]

    def get_logs_by_product(self, product_id: int) -> list[StockLog]:
        query = """
            SELECT id, product_id, type, quantity, note, created_at
            FROM stock_logs
            WHERE product_id = %s
            ORDER BY created_at DESC, id DESC
        """
        with self._cursor() as cursor:
            cursor.execute(query, (product_id,))
            return [self._map_stock_log(row) for row in cursor.fetchall()]
