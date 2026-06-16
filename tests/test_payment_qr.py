import unittest

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.utils.payment_qr import PaymentAccount, build_local_qr_payload, build_vietqr_image_url


class PaymentQrTest(unittest.TestCase):
    def test_build_vietqr_image_url_contains_account_amount_and_content(self):
        account = PaymentAccount(
            bank_code="VCB",
            bank_name="Vietcombank",
            account_number="1234567890",
            account_name="SuperPOS",
        )

        url = build_vietqr_image_url(account, 20000, "SuperPOS HD001")

        self.assertIn("VCB-1234567890-compact2.png", url)
        self.assertIn("amount=20000", url)
        self.assertIn("addInfo=SuperPOS+HD001", url)
        self.assertIn("accountName=SuperPOS", url)

    def test_build_local_qr_payload_contains_transfer_details(self):
        account = PaymentAccount(
            bank_code="VCB",
            bank_name="Vietcombank",
            account_number="1234567890",
            account_name="SuperPOS",
        )

        payload = build_local_qr_payload(account, 89000, "SuperPOS 123")

        self.assertIn("BANK=VCB", payload)
        self.assertIn("ACCOUNT=1234567890", payload)
        self.assertIn("AMOUNT=89000", payload)
        self.assertIn("CONTENT=SuperPOS 123", payload)


if __name__ == "__main__":
    unittest.main()
