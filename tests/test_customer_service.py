import unittest
from decimal import Decimal

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.models.customer import Customer
from app.services.customer_service import CustomerService
from app.services.loyalty_service import LoyaltyService


class FakeCustomerRepository:
    def __init__(self):
        self.customers = {}
        self.recent_purchases = []
        self.next_id = 1

    def find_by_phone(self, phone):
        return next((customer for customer in self.customers.values() if customer.phone == phone), None)

    def create_customer(self, phone, full_name, email):
        customer_id = self.next_id
        self.next_id += 1
        self.customers[customer_id] = Customer(
            id=customer_id,
            phone=phone,
            full_name=full_name,
            email=email,
        )
        return customer_id

    def get_customer_by_id(self, customer_id):
        return self.customers.get(customer_id)

    def update_loyalty(self, customer_id, earned_points, total_amount, rank_level):
        customer = self.customers[customer_id]
        customer.points += earned_points
        customer.total_spent += Decimal(str(total_amount))
        customer.rank_level = rank_level
        return True

    def get_recent_member_purchases(self, limit=3):
        return self.recent_purchases[:limit]


class CustomerServiceTest(unittest.TestCase):
    def test_create_customer(self):
        repo = FakeCustomerRepository()
        service = CustomerService(repo)

        customer_id = service.create_customer("0901234567", "Nguyen Van A", "a@example.com")

        self.assertEqual(customer_id, 1)
        self.assertEqual(repo.customers[customer_id].phone, "0901234567")

    def test_loyalty_points_and_rank(self):
        repo = FakeCustomerRepository()
        customer_id = repo.create_customer("0912345678", "Tran Thi B", "")
        loyalty = LoyaltyService(repo)

        self.assertEqual(loyalty.calculate_earned_points(Decimal("95000")), 9)
        self.assertEqual(loyalty.calculate_rank(350), "gold")

        updated_customer = loyalty.apply_points_after_payment(customer_id, Decimal("1200000"))

        self.assertEqual(updated_customer.points, 120)
        self.assertEqual(updated_customer.rank_level, "silver")

    def test_get_recent_member_purchases_normalizes_rows(self):
        repo = FakeCustomerRepository()
        repo.recent_purchases = [
            {
                "invoice_id": 1,
                "invoice_code": "SEED-0001",
                "customer_id": 2,
                "customer_name": "Tran Thi B",
                "customer_phone": "0912345678",
                "total_amount": Decimal("329000"),
                "payment_method": "card",
                "created_at": None,
            }
        ]
        service = CustomerService(repo)

        purchases = service.get_recent_member_purchases()

        self.assertEqual(purchases[0]["invoice_code"], "SEED-0001")
        self.assertEqual(purchases[0]["customer_name"], "Tran Thi B")
        self.assertEqual(purchases[0]["earned_points"], 32)


if __name__ == "__main__":
    unittest.main()
