from decimal import Decimal
from typing import Optional

from app.core.constants import INVOICE_STATUS_PAID, INVOICE_STATUS_PENDING
from app.models.invoice import Invoice, InvoiceDetail
from app.repositories.base_repository import BaseRepository, get_field


class InvoiceRepository(BaseRepository):
    @staticmethod
    def _map_invoice(row: dict) -> Invoice:
        return Invoice(
            id=row["id"],
            invoice_code=row["invoice_code"],
            user_id=row.get("user_id"),
            customer_id=row.get("customer_id"),
            total_amount=row["total_amount"],
            subtotal_amount=row.get("subtotal_amount") or row["total_amount"],
            discount_amount=row.get("discount_amount") or Decimal("0"),
            discount_percent=row.get("discount_percent") or Decimal("0"),
            customer_money=row.get("customer_money"),
            change_money=row.get("change_money"),
            payment_method=row["payment_method"],
            status=row.get("status") or INVOICE_STATUS_PAID,
            created_at=row.get("created_at"),
        )

    @staticmethod
    def _map_invoice_detail(row: dict) -> InvoiceDetail:
        return InvoiceDetail(
            id=row["id"],
            invoice_id=row.get("invoice_id"),
            product_id=row["product_id"],
            quantity=row["quantity"],
            price=row["price"],
            subtotal=row["subtotal"],
        )

    def create_invoice(self, invoice_data: dict) -> int:
        query = """
            INSERT INTO invoices (
                invoice_code, user_id, customer_id, subtotal_amount,
                discount_amount, discount_percent, total_amount,
                customer_money, change_money, payment_method, status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            get_field(invoice_data, "invoice_code"),
            get_field(invoice_data, "user_id"),
            get_field(invoice_data, "customer_id"),
            get_field(invoice_data, "subtotal_amount", get_field(invoice_data, "total_amount")),
            get_field(invoice_data, "discount_amount", 0),
            get_field(invoice_data, "discount_percent", 0),
            get_field(invoice_data, "total_amount"),
            get_field(invoice_data, "customer_money"),
            get_field(invoice_data, "change_money"),
            get_field(invoice_data, "payment_method", "cash"),
            get_field(invoice_data, "status", INVOICE_STATUS_PAID),
        )
        with self._cursor() as cursor:
            cursor.execute(query, params)
            return cursor.lastrowid

    def create_invoice_detail(self, detail_data: dict) -> int:
        query = """
            INSERT INTO invoice_details (
                invoice_id, product_id, quantity, price, subtotal
            )
            VALUES (%s, %s, %s, %s, %s)
        """
        params = (
            get_field(detail_data, "invoice_id"),
            get_field(detail_data, "product_id"),
            get_field(detail_data, "quantity"),
            get_field(detail_data, "price"),
            get_field(detail_data, "subtotal"),
        )
        with self._cursor() as cursor:
            cursor.execute(query, params)
            return cursor.lastrowid

    def get_invoice_by_id(self, invoice_id: int) -> Optional[Invoice]:
        query = """
            SELECT id, invoice_code, user_id, customer_id,
                   subtotal_amount, discount_amount, discount_percent, total_amount,
                   customer_money, change_money, payment_method, status, created_at
            FROM invoices
            WHERE id = %s
            LIMIT 1
        """
        with self._cursor() as cursor:
            cursor.execute(query, (invoice_id,))
            row = cursor.fetchone()
            return self._map_invoice(row) if row else None

    def get_invoice_details(self, invoice_id: int) -> list[InvoiceDetail]:
        query = """
            SELECT id, invoice_id, product_id, quantity, price, subtotal
            FROM invoice_details
            WHERE invoice_id = %s
            ORDER BY id ASC
        """
        with self._cursor() as cursor:
            cursor.execute(query, (invoice_id,))
            return [self._map_invoice_detail(row) for row in cursor.fetchall()]

    def get_pending_invoices(self, limit: int = 30) -> list[dict]:
        query = """
            SELECT i.id,
                   i.invoice_code,
                   i.user_id,
                   i.customer_id,
                   COALESCE(c.full_name, 'Khach le') AS customer_name,
                   COALESCE(c.phone, '') AS customer_phone,
                   i.subtotal_amount,
                   i.discount_amount,
                   i.discount_percent,
                   i.total_amount,
                   i.customer_money,
                   i.change_money,
                   i.payment_method,
                   i.status,
                   i.created_at
            FROM invoices i
            LEFT JOIN customers c ON c.id = i.customer_id
            WHERE i.status = %s
            ORDER BY i.created_at DESC, i.id DESC
            LIMIT %s
        """
        with self._cursor() as cursor:
            cursor.execute(query, (INVOICE_STATUS_PENDING, limit))
            return cursor.fetchall()

    def update_status(self, invoice_id: int, status: str) -> bool:
        query = "UPDATE invoices SET status = %s WHERE id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (status, invoice_id))
            return cursor.rowcount > 0

    def get_total_revenue(self) -> Decimal:
        query = "SELECT COALESCE(SUM(total_amount), 0) AS total FROM invoices WHERE status = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (INVOICE_STATUS_PAID,))
            row = cursor.fetchone()
            return row["total"] if row else Decimal("0")

    def get_invoice_count(self) -> int:
        query = "SELECT COUNT(*) AS total FROM invoices WHERE status = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (INVOICE_STATUS_PAID,))
            row = cursor.fetchone()
            return int(row["total"]) if row else 0
