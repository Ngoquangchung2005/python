from typing import Any, Optional
import warnings

from app.core.database import Database


class ReportRepository:
    def read_dataframe(self, query: str, params: Optional[tuple[Any, ...]] = None):
        import pandas as pd

        conn = Database.get_connection()
        try:
            with warnings.catch_warnings():
                warnings.filterwarnings(
                    "ignore",
                    message="pandas only supports SQLAlchemy connectable.*",
                    category=UserWarning,
                )
                return pd.read_sql(query, conn, params=params)
        finally:
            if conn.is_connected():
                conn.close()

    def fetch_invoices(self):
        query = """
            SELECT id, invoice_code, user_id, customer_id,
                   subtotal_amount, discount_amount, discount_percent, total_amount,
                   customer_money, change_money, payment_method, status, created_at
            FROM invoices
            WHERE status = 'paid'
        """
        return self.read_dataframe(query)

    def fetch_recent_invoices(self, limit: int = 8):
        query = """
            SELECT i.id,
                   i.invoice_code,
                   COALESCE(c.full_name, 'Khach le') AS customer_name,
                   COALESCE(c.phone, '') AS customer_phone,
                   COALESCE(u.full_name, 'Unknown') AS staff_name,
                   i.subtotal_amount,
                   i.discount_amount,
                   i.discount_percent,
                   i.total_amount,
                   i.payment_method,
                   i.status,
                   i.created_at
            FROM invoices i
            LEFT JOIN customers c ON c.id = i.customer_id
            LEFT JOIN users u ON u.id = i.user_id
            ORDER BY i.created_at DESC, i.id DESC
            LIMIT %s
        """
        return self.read_dataframe(query, (limit,))

    def fetch_invoice_pdf_header(self, invoice_id: int) -> dict[str, Any] | None:
        query = """
            SELECT i.id,
                   i.invoice_code,
                   i.user_id,
                   i.customer_id,
                   i.subtotal_amount,
                   i.discount_amount,
                   i.discount_percent,
                   i.total_amount,
                   i.customer_money,
                   i.change_money,
                   i.payment_method,
                   i.status,
                   i.created_at,
                   COALESCE(u.full_name, 'Unknown') AS cashier_name,
                   c.full_name AS customer_full_name,
                   c.phone AS customer_phone,
                   c.rank_level AS customer_rank_level,
                   c.points AS customer_points
            FROM invoices i
            LEFT JOIN users u ON u.id = i.user_id
            LEFT JOIN customers c ON c.id = i.customer_id
            WHERE i.id = %s
            LIMIT 1
        """
        with Database.cursor() as cursor:
            cursor.execute(query, (invoice_id,))
            return cursor.fetchone()

    def fetch_invoice_details(self, invoice_id: int) -> list[dict[str, Any]]:
        query = """
            SELECT d.product_id,
                   p.product_code,
                   p.name,
                   d.price,
                   d.quantity,
                   d.subtotal
            FROM invoice_details d
            JOIN products p ON p.id = d.product_id
            WHERE d.invoice_id = %s
            ORDER BY d.id ASC
        """
        with Database.cursor() as cursor:
            cursor.execute(query, (invoice_id,))
            return cursor.fetchall()

    def fetch_invoice_pdf_details(self, invoice_id: int) -> list[dict[str, Any]]:
        return self.fetch_invoice_details(invoice_id)

    def fetch_sales_details(self):
        query = """
            SELECT i.id AS invoice_id,
                   i.invoice_code,
                   i.customer_id,
                   i.total_amount AS invoice_total,
                   i.created_at,
                   d.product_id,
                   d.quantity,
                   d.price,
                   d.subtotal,
                   p.product_code,
                   p.name AS product_name,
                   p.cost_price,
                   p.category_id,
                   c.name AS category_name
            FROM invoice_details d
            JOIN invoices i ON i.id = d.invoice_id
            JOIN products p ON p.id = d.product_id
            LEFT JOIN categories c ON c.id = p.category_id
        """
        return self.read_dataframe(query)

    def fetch_products_with_categories(self):
        query = """
            SELECT p.id,
                   p.product_code,
                   p.name AS product_name,
                   p.quantity,
                   p.min_quantity,
                   p.status,
                   c.name AS category_name
            FROM products p
            LEFT JOIN categories c ON c.id = p.category_id
        """
        return self.read_dataframe(query)

    def fetch_customers(self):
        query = """
            SELECT id, phone, full_name, email, points, rank_level,
                   total_spent, status, created_at
            FROM customers
        """
        return self.read_dataframe(query)
