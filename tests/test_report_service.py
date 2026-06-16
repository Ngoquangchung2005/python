import unittest
import zipfile
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.services.exceptions import ValidationError
from app.services.report_service import ReportService


class FakeReportRepository:
    def fetch_invoice_details(self, invoice_id):
        if invoice_id == 1:
            return [
                {
                    "product_id": 10,
                    "product_code": "SP001",
                    "name": "Coca Cola",
                    "price": "10000",
                    "quantity": 2,
                    "subtotal": "20000",
                }
            ]
        return []


class ReportServiceTest(unittest.TestCase):
    def make_service(self):
        return ReportService(report_repository=FakeReportRepository())

    def test_get_invoice_details_normalizes_product_rows(self):
        details = self.make_service().get_invoice_details(1)

        self.assertEqual(details[0]["product_code"], "SP001")
        self.assertEqual(details[0]["quantity"], 2)
        self.assertEqual(details[0]["price"], Decimal("10000"))
        self.assertEqual(details[0]["subtotal"], Decimal("20000"))

    def test_get_invoice_details_rejects_invalid_invoice_id(self):
        with self.assertRaises(ValidationError):
            self.make_service().get_invoice_details(0)

    def test_export_invoices_csv_writes_filtered_invoice_rows(self):
        invoice = {
            "invoice_code": "SEED-0001",
            "customer_name": "Nguyen Van A",
            "customer_phone": "0901234567",
            "staff_name": "Staff User",
            "total_amount": Decimal("153000"),
            "payment_method": "bank_transfer",
            "status": "paid",
            "created_at": None,
        }

        with TemporaryDirectory() as tmpdir:
            path = self.make_service().export_invoices_csv([invoice], tmpdir)
            content = Path(path).read_text(encoding="utf-8-sig")

        self.assertIn("Mã hóa đơn", content)
        self.assertIn("SEED-0001", content)
        self.assertIn("Chuyển khoản", content)

    def test_export_invoices_csv_rejects_empty_rows(self):
        with self.assertRaises(ValidationError):
            self.make_service().export_invoices_csv([])

    def test_export_summary_report_csv_writes_multiple_sections(self):
        with TemporaryDirectory() as tmpdir:
            path = self.make_service().export_summary_report_csv(self._summary_payload(), tmpdir)
            content = Path(path).read_text(encoding="utf-8-sig")

        self.assertTrue(path.endswith(".csv"))
        self.assertIn("BÁO CÁO TỔNG HỢP", content)
        self.assertIn("Coca Cola", content)
        self.assertIn("SEED-0001", content)

    def test_export_summary_report_xlsx_writes_excel_workbook(self):
        with TemporaryDirectory() as tmpdir:
            path = self.make_service().export_summary_report_xlsx(self._summary_payload(), tmpdir)
            with zipfile.ZipFile(path) as workbook:
                names = set(workbook.namelist())
                first_sheet = workbook.read("xl/worksheets/sheet1.xml").decode("utf-8")
                invoice_sheet = workbook.read("xl/worksheets/sheet8.xml").decode("utf-8")

        self.assertTrue(path.endswith(".xlsx"))
        self.assertIn("xl/workbook.xml", names)
        self.assertIn("Tổng quan", first_sheet)
        self.assertIn("SEED-0001", invoice_sheet)

    def _summary_payload(self):
        return {
            "filters": {
                "from_date": "01/06/2026",
                "to_date": "10/06/2026",
                "report_type": "Tổng quan",
                "category": "Tất cả danh mục",
            },
            "metrics": {
                "total_revenue": Decimal("153000"),
                "invoice_count": 1,
                "active_product_count": 16,
                "low_stock_count": 2,
                "total_customers": 6,
                "new_customers_this_month": 4,
                "gold_diamond_customers": 3,
            },
            "revenue_rows": [
                {"date": None, "invoice_count": 1, "revenue": Decimal("153000")},
            ],
            "profit_rows": [
                {"date": None, "estimated_profit": Decimal("45000")},
            ],
            "top_products": [
                {
                    "product_code": "SP001",
                    "product_name": "Coca Cola",
                    "total_quantity": 6,
                    "revenue": Decimal("60000"),
                }
            ],
            "category_rows": [
                {"category_name": "Đồ uống", "product_count": 4},
            ],
            "member_guest_rows": [
                {"customer_type": "Member", "revenue": Decimal("153000"), "invoice_count": 1},
            ],
            "top_customers": [
                {
                    "id": 1,
                    "phone": "0901234567",
                    "full_name": "Nguyen Van A",
                    "rank_level": "silver",
                    "total_spent": Decimal("1800000"),
                }
            ],
            "invoice_rows": [
                {
                    "invoice_code": "SEED-0001",
                    "customer_name": "Nguyen Van A",
                    "customer_phone": "0901234567",
                    "staff_name": "Staff User",
                    "subtotal_amount": Decimal("153000"),
                    "discount_amount": Decimal("0"),
                    "discount_percent": Decimal("0"),
                    "total_amount": Decimal("153000"),
                    "payment_method": "bank_transfer",
                    "status": "paid",
                    "created_at": None,
                }
            ],
        }


if __name__ == "__main__":
    unittest.main()
