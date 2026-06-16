from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class StockLog:
    id: Optional[int]
    product_id: Optional[int]
    type: str
    quantity: int
    note: Optional[str] = None
    created_at: Optional[datetime] = None
