import unittest
from decimal import Decimal

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.models.product import Product
from app.services.exceptions import StockError
from app.services.sale_service import SaleService


class FakeProductRepository:
    def __init__(self, product=None):
        self.product = product

    def find_by_code(self, product_code):
        if self.product and self.product.product_code == product_code:
            return self.product
        return None


class SaleServiceTest(unittest.TestCase):
    def make_service(self, product=None):
        return SaleService(
            product_repository=FakeProductRepository(product),
            invoice_repository=object(),
            stock_repository=object(),
            customer_repository=object(),
            user_repository=object(),
        )

    def test_calculate_total(self):
        service = self.make_service()
        total = service.calculate_total(
            [
                {
                    "product_id": 1,
                    "product_code": "SP001",
                    "name": "Coca Cola",
                    "price": Decimal("10000"),
                    "quantity": 2,
                },
                {
                    "product_id": 2,
                    "product_code": "SP002",
                    "name": "Mi Hao Hao",
                    "price": Decimal("4500"),
                    "quantity": 3,
                },
            ]
        )

        self.assertEqual(total, Decimal("33500"))

    def test_add_product_does_not_allow_sale_beyond_stock(self):
        product = Product(
            id=1,
            product_code="SP001",
            name="Coca Cola",
            category_id=1,
            cost_price=Decimal("7000"),
            price=Decimal("10000"),
            quantity=1,
            min_quantity=10,
        )
        service = self.make_service(product)

        with self.assertRaises(StockError):
            service.add_product_to_cart([], "SP001", 2)


if __name__ == "__main__":
    unittest.main()
