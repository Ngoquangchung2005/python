from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import Any
from urllib.error import URLError
from urllib.parse import quote_plus
from urllib.request import urlopen

import qrcode

from config import settings


@dataclass(frozen=True)
class PaymentAccount:
    bank_code: str
    bank_name: str
    account_number: str
    account_name: str
    qr_template: str = "compact2"

    @property
    def display_bank(self) -> str:
        if self.bank_name and self.bank_code:
            return f"{self.bank_name} ({self.bank_code})"
        return self.bank_name or self.bank_code


def get_payment_account() -> PaymentAccount:
    return PaymentAccount(
        bank_code=settings.PAYMENT_BANK_CODE.strip(),
        bank_name=settings.PAYMENT_BANK_NAME.strip(),
        account_number=settings.PAYMENT_ACCOUNT_NUMBER.strip(),
        account_name=settings.PAYMENT_ACCOUNT_NAME.strip(),
        qr_template=(settings.PAYMENT_QR_TEMPLATE or "compact2").strip() or "compact2",
    )


def build_payment_reference(amount: Any, prefix: str | None = None) -> str:
    clean_prefix = (prefix or settings.PAYMENT_TRANSFER_CONTENT_PREFIX or "SuperPOS").strip()
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{clean_prefix} {timestamp} {_to_int_vnd(amount)}"


def build_vietqr_image_url(account: PaymentAccount, amount: Any, content: str) -> str:
    bank_code = quote_plus(account.bank_code)
    account_number = quote_plus(account.account_number)
    template = quote_plus(account.qr_template)
    amount_value = _to_int_vnd(amount)
    add_info = quote_plus(content)
    account_name = quote_plus(account.account_name)
    return (
        f"https://img.vietqr.io/image/{bank_code}-{account_number}-{template}.png"
        f"?amount={amount_value}&addInfo={add_info}&accountName={account_name}"
    )


def fetch_vietqr_png(account: PaymentAccount, amount: Any, content: str) -> bytes | None:
    if not account.bank_code or not account.account_number:
        return None

    url = build_vietqr_image_url(account, amount, content)
    try:
        with urlopen(url, timeout=settings.PAYMENT_QR_IMAGE_TIMEOUT_SECONDS) as response:
            data = response.read()
    except (OSError, URLError, TimeoutError):
        return None
    return data or None


def build_local_qr_payload(account: PaymentAccount, amount: Any, content: str) -> str:
    return "\n".join(
        [
            "SUPERPOS BANK TRANSFER",
            f"BANK={account.bank_code}",
            f"ACCOUNT={account.account_number}",
            f"NAME={account.account_name}",
            f"AMOUNT={_to_int_vnd(amount)}",
            f"CONTENT={content}",
        ]
    )


def make_qr_png_bytes(payload: str) -> bytes:
    image = qrcode.make(payload)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _to_int_vnd(amount: Any) -> int:
    try:
        return max(0, int(Decimal(str(amount or 0))))
    except (InvalidOperation, TypeError, ValueError):
        return 0
