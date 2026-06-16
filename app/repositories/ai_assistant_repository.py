from __future__ import annotations

import math
from decimal import Decimal
from typing import Any

from app.core.database import Database


class AIAssistantRepository:
    def fetch_business_snapshot(self) -> dict[str, Any]:
        return {
            "summary": self.fetch_summary(),
            "top_products": self.fetch_top_selling_products(),
            "top_customers": self.fetch_top_customers(),
            "restock_candidates": self.fetch_restock_candidates(),
        }

    def fetch_summary(self) -> dict[str, Any]:
        invoice_summary = self._fetch_one(
            """
            SELECT COUNT(*) AS invoice_count,
                   COALESCE(SUM(total_amount), 0) AS total_revenue,
                   COALESCE(AVG(total_amount), 0) AS average_invoice_value
            FROM invoices
            """
        )
        product_summary = self._fetch_one(
            """
            SELECT COUNT(*) AS active_products,
                   COALESCE(SUM(CASE WHEN quantity <= min_quantity THEN 1 ELSE 0 END), 0) AS low_stock_products
            FROM products
            WHERE status = 'active'
            """
        )
        customer_summary = self._fetch_one(
            """
            SELECT COUNT(*) AS active_customers
            FROM customers
            WHERE status = 'active'
            """
        )

        return self._normalize_row(
            {
                **invoice_summary,
                **product_summary,
                **customer_summary,
            }
        )

    def fetch_top_selling_products(self, limit: int = 10) -> list[dict[str, Any]]:
        rows = self._fetch_all(
            """
            SELECT p.product_code,
                   p.name AS product_name,
                   p.quantity AS current_quantity,
                   p.min_quantity,
                   COALESCE(SUM(d.quantity), 0) AS sold_quantity,
                   COALESCE(SUM(d.subtotal), 0) AS revenue
            FROM products p
            JOIN invoice_details d ON d.product_id = p.id
            JOIN invoices i ON i.id = d.invoice_id
            GROUP BY p.id, p.product_code, p.name, p.quantity, p.min_quantity
            ORDER BY sold_quantity DESC, revenue DESC
            LIMIT %s
            """,
            (limit,),
        )
        return [self._normalize_row(row) for row in rows]

    def fetch_top_customers(self, limit: int = 10) -> list[dict[str, Any]]:
        rows = self._fetch_all(
            """
            SELECT c.full_name,
                   c.phone,
                   c.rank_level,
                   c.points,
                   COUNT(i.id) AS invoice_count,
                   COALESCE(SUM(i.total_amount), 0) AS total_spent,
                   MAX(i.created_at) AS last_purchase_at
            FROM customers c
            JOIN invoices i ON i.customer_id = c.id
            WHERE c.status = 'active'
            GROUP BY c.id, c.full_name, c.phone, c.rank_level, c.points
            ORDER BY total_spent DESC, invoice_count DESC
            LIMIT %s
            """,
            (limit,),
        )
        return [self._normalize_row(row) for row in rows]

    def fetch_restock_candidates(self, limit: int = 10, days: int = 30) -> list[dict[str, Any]]:
        rows = self._fetch_all(
            """
            SELECT p.product_code,
                   p.name AS product_name,
                   p.quantity AS current_quantity,
                   p.min_quantity,
                   COALESCE(SUM(CASE WHEN i.id IS NULL THEN 0 ELSE d.quantity END), 0) AS sold_recent
            FROM products p
            LEFT JOIN invoice_details d ON d.product_id = p.id
            LEFT JOIN invoices i
                ON i.id = d.invoice_id
               AND i.created_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
            WHERE p.status = 'active'
            GROUP BY p.id, p.product_code, p.name, p.quantity, p.min_quantity
            """,
            (days,),
        )

        candidates = []
        for row in rows:
            normalized = self._normalize_row(row)
            current_quantity = int(normalized.get("current_quantity") or 0)
            min_quantity = int(normalized.get("min_quantity") or 0)
            sold_recent = int(normalized.get("sold_recent") or 0)
            average_daily_sales = sold_recent / max(days, 1)
            days_left = None if average_daily_sales <= 0 else current_quantity / average_daily_sales

            below_minimum = current_quantity <= min_quantity
            selling_fast = days_left is not None and days_left <= 7
            suggested_import = 0

            if below_minimum:
                suggested_import = max(suggested_import, max(min_quantity * 2 - current_quantity, min_quantity))
            if average_daily_sales > 0:
                suggested_import = max(suggested_import, math.ceil(average_daily_sales * 14 - current_quantity))

            if not below_minimum and not selling_fast and suggested_import <= 0:
                continue

            normalized.update(
                {
                    "average_daily_sales": round(average_daily_sales, 2),
                    "days_left": None if days_left is None else round(days_left, 1),
                    "suggested_import": max(0, int(suggested_import)),
                    "reason": "Tồn dưới mức tối thiểu" if below_minimum else "Bán nhanh trong 30 ngày gần đây",
                }
            )
            candidates.append(normalized)

        candidates.sort(
            key=lambda item: (
                0 if item["reason"] == "Tồn dưới mức tối thiểu" else 1,
                item["days_left"] if item["days_left"] is not None else 9999,
                -int(item["sold_recent"] or 0),
            )
        )
        return candidates[:limit]

    def _fetch_all(self, query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        with Database.cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()

    def _fetch_one(self, query: str, params: tuple[Any, ...] = ()) -> dict[str, Any]:
        with Database.cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchone() or {}

    def _normalize_row(self, row: dict[str, Any]) -> dict[str, Any]:
        normalized = {}
        for key, value in row.items():
            if isinstance(value, Decimal):
                normalized[key] = int(value) if value == value.to_integral_value() else float(value)
            elif hasattr(value, "isoformat"):
                normalized[key] = value.isoformat(sep=" ", timespec="seconds")
            else:
                normalized[key] = value
        return normalized
