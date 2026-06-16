from typing import Any, Optional

from app.core.constants import (
    CUSTOMER_STATUS_ACTIVE,
    RANK_BRONZE,
    RANK_DIAMOND,
    RANK_GOLD,
    RANK_SILVER,
)
from app.models.customer import Customer
from app.repositories.base_repository import BaseRepository


class CustomerRepository(BaseRepository):
    @staticmethod
    def _map_customer(row: dict) -> Customer:
        return Customer(
            id=row["id"],
            phone=row["phone"],
            full_name=row.get("full_name"),
            email=row.get("email"),
            points=row["points"],
            rank_level=row["rank_level"],
            total_spent=row["total_spent"],
            status=row["status"],
            created_at=row.get("created_at"),
        )

    def find_by_phone(self, phone: str) -> Optional[Customer]:
        query = """
            SELECT id, phone, full_name, email, points, rank_level,
                   total_spent, status, created_at
            FROM customers
            WHERE phone = %s
            LIMIT 1
        """
        with self._cursor() as cursor:
            cursor.execute(query, (phone,))
            row = cursor.fetchone()
            return self._map_customer(row) if row else None

    def create_customer(
        self,
        phone: str,
        full_name: str,
        email: str = "",
    ) -> int:
        query = """
            INSERT INTO customers (phone, full_name, email)
            VALUES (%s, %s, %s)
        """
        with self._cursor() as cursor:
            cursor.execute(query, (phone, full_name, email))
            return cursor.lastrowid

    def update_customer(
        self,
        customer_id: int,
        full_name: str,
        email: str,
        status: str,
    ) -> bool:
        query = """
            UPDATE customers
            SET full_name = %s,
                email = %s,
                status = %s
            WHERE id = %s
        """
        with self._cursor() as cursor:
            cursor.execute(query, (full_name, email, status, customer_id))
            return cursor.rowcount > 0

    def update_loyalty(
        self,
        customer_id: int,
        earned_points: int,
        total_amount,
        rank_level: str,
    ) -> bool:
        query = """
            UPDATE customers
            SET points = points + %s,
                rank_level = %s,
                total_spent = COALESCE(total_spent, 0) + %s
            WHERE id = %s
        """
        params = (
            earned_points,
            rank_level,
            total_amount,
            customer_id,
        )
        with self._cursor() as cursor:
            cursor.execute(query, params)
            return cursor.rowcount > 0

    def get_all_customers(self) -> list[Customer]:
        query = """
            SELECT id, phone, full_name, email, points, rank_level,
                   total_spent, status, created_at
            FROM customers
            ORDER BY created_at DESC, id DESC
        """
        with self._cursor() as cursor:
            cursor.execute(query)
            return [self._map_customer(row) for row in cursor.fetchall()]

    def search_customers(self, keyword: str) -> list[Customer]:
        query = """
            SELECT id, phone, full_name, email, points, rank_level,
                   total_spent, status, created_at
            FROM customers
            WHERE phone LIKE %s OR full_name LIKE %s
            ORDER BY created_at DESC, id DESC
        """
        search_value = f"%{keyword}%"
        with self._cursor() as cursor:
            cursor.execute(query, (search_value, search_value))
            return [self._map_customer(row) for row in cursor.fetchall()]

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        query = """
            SELECT id, phone, full_name, email, points, rank_level,
                   total_spent, status, created_at
            FROM customers
            WHERE id = %s
            LIMIT 1
        """
        with self._cursor() as cursor:
            cursor.execute(query, (customer_id,))
            row = cursor.fetchone()
            return self._map_customer(row) if row else None

    def get_recent_member_purchases(self, limit: int = 3) -> list[dict[str, Any]]:
        query = """
            SELECT i.id AS invoice_id,
                   i.invoice_code,
                   i.customer_id,
                   c.full_name AS customer_name,
                   c.phone AS customer_phone,
                   i.total_amount,
                   i.payment_method,
                   i.created_at
            FROM invoices i
            JOIN customers c ON c.id = i.customer_id
            ORDER BY i.created_at DESC, i.id DESC
            LIMIT %s
        """
        with self._cursor() as cursor:
            cursor.execute(query, (limit,))
            return cursor.fetchall()

    def get_total_customers(self) -> int:
        query = """
            SELECT COUNT(*) AS total
            FROM customers
            WHERE status = %s
        """
        with self._cursor() as cursor:
            cursor.execute(query, (CUSTOMER_STATUS_ACTIVE,))
            row = cursor.fetchone()
            return int(row["total"]) if row else 0

    def get_new_customers_this_month(self) -> int:
        query = """
            SELECT COUNT(*) AS total
            FROM customers
            WHERE status = %s
              AND YEAR(created_at) = YEAR(CURRENT_DATE())
              AND MONTH(created_at) = MONTH(CURRENT_DATE())
        """
        with self._cursor() as cursor:
            cursor.execute(query, (CUSTOMER_STATUS_ACTIVE,))
            row = cursor.fetchone()
            return int(row["total"]) if row else 0

    def get_gold_diamond_customers_count(self) -> int:
        query = """
            SELECT COUNT(*) AS total
            FROM customers
            WHERE status = %s
              AND rank_level IN ('gold', 'diamond')
        """
        with self._cursor() as cursor:
            cursor.execute(query, (CUSTOMER_STATUS_ACTIVE,))
            row = cursor.fetchone()
            return int(row["total"]) if row else 0

    def recalculate_rank_levels(
        self,
        silver_points: int,
        gold_points: int,
        diamond_points: int,
    ) -> bool:
        query = """
            UPDATE customers
            SET rank_level = CASE
                WHEN COALESCE(points, 0) >= %s THEN %s
                WHEN COALESCE(points, 0) >= %s THEN %s
                WHEN COALESCE(points, 0) >= %s THEN %s
                ELSE %s
            END
        """
        params = (
            diamond_points,
            RANK_DIAMOND,
            gold_points,
            RANK_GOLD,
            silver_points,
            RANK_SILVER,
            RANK_BRONZE,
        )
        with self._cursor() as cursor:
            cursor.execute(query, params)
            return True
