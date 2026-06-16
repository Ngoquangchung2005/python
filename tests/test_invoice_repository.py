import unittest
from decimal import Decimal

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.repositories.invoice_repository import InvoiceRepository


class FakeCursor:
    lastrowid = 42

    def __init__(self):
        self.query = ""
        self.params = ()

    def execute(self, query, params=()):
        self.query = query
        self.params = params

    def close(self):
        pass


class FakeConnection:
    def __init__(self):
        self.cursor_instance = FakeCursor()

    def cursor(self, dictionary=True):
        return self.cursor_instance


class InvoiceRepositoryTest(unittest.TestCase):
    def test_create_invoice_persists_discount_fields(self):
        connection = FakeConnection()
        repository = InvoiceRepository(connection)

        invoice_id = repository.create_invoice(
            {
                "invoice_code": "HD-001",
                "user_id": 1,
                "customer_id": 2,
                "subtotal_amount": Decimal("100000"),
                "discount_amount": Decimal("5000"),
                "discount_percent": Decimal("5"),
                "total_amount": Decimal("95000"),
                "customer_money": Decimal("95000"),
                "change_money": Decimal("0"),
                "payment_method": "card",
            }
        )

        self.assertEqual(invoice_id, 42)
        self.assertIn("subtotal_amount", connection.cursor_instance.query)
        self.assertIn("discount_amount", connection.cursor_instance.query)
        self.assertIn("discount_percent", connection.cursor_instance.query)
        self.assertEqual(connection.cursor_instance.params[3], Decimal("100000"))
        self.assertEqual(connection.cursor_instance.params[4], Decimal("5000"))
        self.assertEqual(connection.cursor_instance.params[5], Decimal("5"))
        self.assertEqual(connection.cursor_instance.params[6], Decimal("95000"))


if __name__ == "__main__":
    unittest.main()
