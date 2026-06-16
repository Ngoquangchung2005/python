from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class InvoiceDetail:
    id: Optional[int]
    invoice_id: Optional[int]
    product_id: int
    quantity: int
    price: Decimal
    subtotal: Decimal


@dataclass
class Invoice:
    id: Optional[int]
    invoice_code: str
    user_id: Optional[int]
    customer_id: Optional[int]
    total_amount: Decimal
    subtotal_amount: Decimal = Decimal("0")
    discount_amount: Decimal = Decimal("0")
    discount_percent: Decimal = Decimal("0")
    customer_money: Optional[Decimal] = None
    change_money: Optional[Decimal] = None
    payment_method: str = "cash"
    status: str = "paid"
    created_at: Optional[datetime] = None
    details: list[InvoiceDetail] = field(default_factory=list)
