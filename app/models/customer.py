from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class Customer:
    id: Optional[int]
    phone: str
    full_name: Optional[str] = None
    email: Optional[str] = None
    points: int = 0
    rank_level: str = "bronze"
    total_spent: Decimal = Decimal("0")
    status: str = "active"
    created_at: Optional[datetime] = None
