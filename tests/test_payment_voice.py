import unittest
from decimal import Decimal

from tests.test_bootstrap import configure_test_environment

configure_test_environment()

from app.utils.payment_voice import payment_received_message


class PaymentVoiceTest(unittest.TestCase):
    def test_payment_received_message_formats_thousands(self):
        self.assertEqual(
            payment_received_message(20000),
            "Thanh toán thành công hai mươi nghìn đồng",
        )

    def test_payment_received_message_formats_mixed_amount(self):
        self.assertEqual(
            payment_received_message(Decimal("1250000")),
            "Thanh toán thành công một triệu hai trăm năm mươi nghìn đồng",
        )

    def test_payment_received_message_formats_invoice_amount(self):
        self.assertEqual(
            payment_received_message(89000),
            "Thanh toán thành công tám mươi chín nghìn đồng",
        )

    def test_payment_received_message_formats_zero(self):
        self.assertEqual(payment_received_message(None), "Thanh toán thành công không đồng")


if __name__ == "__main__":
    unittest.main()
