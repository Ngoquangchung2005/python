import unittest

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.services.ai_assistant_service import AIAssistantService
from app.services.exceptions import ValidationError


class FakeAssistantRepository:
    def fetch_business_snapshot(self):
        return {
            "summary": {
                "invoice_count": 4,
                "total_revenue": 450000,
                "active_products": 2,
                "low_stock_products": 1,
                "active_customers": 1,
            },
            "top_products": [
                {
                    "product_code": "SP001",
                    "product_name": "Coca Cola",
                    "sold_quantity": 12,
                    "revenue": 120000,
                    "current_quantity": 8,
                    "min_quantity": 10,
                }
            ],
            "top_customers": [
                {
                    "full_name": "Nguyen Van A",
                    "phone": "0901234567",
                    "rank_level": "silver",
                    "points": 120,
                    "invoice_count": 3,
                    "total_spent": 320000,
                }
            ],
            "restock_candidates": [
                {
                    "product_code": "SP001",
                    "product_name": "Coca Cola",
                    "current_quantity": 8,
                    "min_quantity": 10,
                    "sold_recent": 12,
                    "suggested_import": 12,
                    "reason": "Tồn dưới mức tối thiểu",
                }
            ],
        }


class FakeOpenRouterClient:
    model = "test/model"

    def __init__(self):
        self.messages = []
        self.called = False

    def chat(self, messages, max_tokens=700, temperature=0.2):
        self.called = True
        self.messages = messages
        return "Coca Cola là sản phẩm bán chạy nhất với 12 sản phẩm đã bán."


class AIAssistantServiceTest(unittest.TestCase):
    def test_ask_sends_mysql_snapshot_to_openrouter_for_freeform_question(self):
        client = FakeOpenRouterClient()
        service = AIAssistantService(FakeAssistantRepository(), client)

        result = service.ask("Hãy nhận xét tình hình kinh doanh")

        self.assertEqual(result["model"], "test/model")
        self.assertIn("Coca Cola", result["answer"])
        self.assertEqual(result["context"]["top_products"][0]["product_code"], "SP001")
        self.assertTrue(client.called)
        self.assertIn("Hãy nhận xét tình hình kinh doanh", client.messages[1]["content"])
        self.assertIn("SP001", client.messages[1]["content"])

    def test_ask_answers_common_restock_question_locally(self):
        client = FakeOpenRouterClient()
        service = AIAssistantService(FakeAssistantRepository(), client)

        result = service.ask("Sản phẩm nào nên nhập thêm?")

        self.assertEqual(result["model"], "MySQL nhanh")
        self.assertIn("Sản phẩm nên nhập thêm", result["answer"])
        self.assertIn("Coca Cola", result["answer"])
        self.assertFalse(client.called)

    def test_ask_requires_question(self):
        service = AIAssistantService(FakeAssistantRepository(), FakeOpenRouterClient())

        with self.assertRaises(ValidationError):
            service.ask("  ")


if __name__ == "__main__":
    unittest.main()
