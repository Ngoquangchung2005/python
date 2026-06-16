import unittest
from contextlib import contextmanager
from decimal import Decimal
from unittest.mock import patch

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.models.product import Product
from app.services.exceptions import StockError
from app.services.stock_service import StockService


@contextmanager
def fake_transaction():
    yield object()


class FakeProductRepository:
    product = None
    updated_quantity = None

    def __init__(self, _connection=None):
        pass

    def get_by_id(self, product_id):
        return self.product if self.product and self.product.id == product_id else None

    def update_quantity(self, _product_id, new_quantity):
        self.__class__.updated_quantity = new_quantity
        self.product.quantity = new_quantity
        return True


class FakeStockRepository:
    logs = []

    def __init__(self, _connection=None):
        pass

    def create_stock_log(self, product_id, type, quantity, note):
        self.__class__.logs.append((product_id, type, quantity, note))
        return len(self.logs)


class StockServiceTest(unittest.TestCase):
    def setUp(self):
        FakeProductRepository.product = Product(
            id=1,
            product_code="SP001",
            name="Coca Cola",
            category_id=1,
            cost_price=Decimal("7000"),
            price=Decimal("10000"),
            quantity=10,
            min_quantity=5,
        )
        FakeProductRepository.updated_quantity = None
        FakeStockRepository.logs = []

    def make_service(self):
        return StockService(product_repository=object(), stock_repository=object())

    def test_import_stock_increases_quantity_and_logs(self):
        with patch("app.services.stock_service.Database.transaction", return_value=fake_transaction()), patch(
            "app.services.stock_service.ProductRepository",
            FakeProductRepository,
        ), patch("app.services.stock_service.StockRepository", FakeStockRepository):
            self.make_service().import_stock(1, 5, "Nhap hang")

        self.assertEqual(FakeProductRepository.updated_quantity, 15)
        self.assertEqual(FakeStockRepository.logs[0][1], "import")

    def test_export_stock_does_not_allow_negative_inventory(self):
        with patch("app.services.stock_service.Database.transaction", return_value=fake_transaction()), patch(
            "app.services.stock_service.ProductRepository",
            FakeProductRepository,
        ), patch("app.services.stock_service.StockRepository", FakeStockRepository):
            with self.assertRaises(StockError):
                self.make_service().export_stock(1, 11, "Xuat hang")


if __name__ == "__main__":
    unittest.main()
