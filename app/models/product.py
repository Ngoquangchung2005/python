from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class Product:
    id: Optional[int]
    product_code: str
    name: str
    category_id: Optional[int]
    cost_price: Decimal
    price: Decimal
    quantity: int = 0
    min_quantity: int = 10
    image: Optional[str] = None
    status: str = "active"
    created_at: Optional[datetime] = None
