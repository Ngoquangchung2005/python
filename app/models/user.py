from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: Optional[int]
    username: str
    password: str
    full_name: str
    role: str = "staff"
    created_at: Optional[datetime] = None
    email: Optional[str] = None
