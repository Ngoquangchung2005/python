import tempfile
import unittest
from pathlib import Path

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.services import sepay_webhook_server


class SepayWebhookServerTest(unittest.TestCase):
    def test_find_matching_transaction_by_reference_and_amount(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            original_log = sepay_webhook_server.settings.SEPAY_TRANSACTION_LOG
            original_account = sepay_webhook_server.settings.PAYMENT_ACCOUNT_NUMBER
            sepay_webhook_server.settings.SEPAY_TRANSACTION_LOG = str(Path(temp_dir) / "sepay.jsonl")
            sepay_webhook_server.settings.PAYMENT_ACCOUNT_NUMBER = "1234567890"
            try:
                sepay_webhook_server.record_sepay_transaction(
                    {
                        "id": 1,
                        "accountNumber": "1234567890",
                        "content": "HD202606130001 chuyen tien",
                        "transferType": "in",
                        "transferAmount": 89000,
                    }
                )

                match = sepay_webhook_server.find_matching_sepay_transaction(
                    "HD202606130001",
                    89000,
                )

                self.assertIsNotNone(match)
                self.assertEqual(match["id"], 1)
            finally:
                sepay_webhook_server.settings.SEPAY_TRANSACTION_LOG = original_log
                sepay_webhook_server.settings.PAYMENT_ACCOUNT_NUMBER = original_account

    def test_does_not_match_wrong_amount(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            original_log = sepay_webhook_server.settings.SEPAY_TRANSACTION_LOG
            original_account = sepay_webhook_server.settings.PAYMENT_ACCOUNT_NUMBER
            sepay_webhook_server.settings.SEPAY_TRANSACTION_LOG = str(Path(temp_dir) / "sepay.jsonl")
            sepay_webhook_server.settings.PAYMENT_ACCOUNT_NUMBER = "1234567890"
            try:
                sepay_webhook_server.record_sepay_transaction(
                    {
                        "id": 1,
                        "accountNumber": "1234567890",
                        "content": "HD202606130001 chuyen tien",
                        "transferType": "in",
                        "transferAmount": 1000,
                    }
                )

                match = sepay_webhook_server.find_matching_sepay_transaction(
                    "HD202606130001",
                    89000,
                )

                self.assertIsNone(match)
            finally:
                sepay_webhook_server.settings.SEPAY_TRANSACTION_LOG = original_log
                sepay_webhook_server.settings.PAYMENT_ACCOUNT_NUMBER = original_account


if __name__ == "__main__":
    unittest.main()
