from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from app.core.constants import RANK_BRONZE, RANK_DIAMOND, RANK_GOLD, RANK_SILVER
from app.repositories.customer_repository import CustomerRepository
from app.repositories.loyalty_settings_repository import LoyaltySettingsRepository
from app.services.exceptions import ValidationError


class LoyaltySettingsService:
    RANK_ORDER = [RANK_BRONZE, RANK_SILVER, RANK_GOLD, RANK_DIAMOND]
    RANK_LABELS = {
        RANK_BRONZE: "Đồng",
        RANK_SILVER: "Bạc",
        RANK_GOLD: "Vàng",
        RANK_DIAMOND: "Kim cương",
    }

    def __init__(
        self,
        repository: LoyaltySettingsRepository | None = None,
        customer_repository: CustomerRepository | None = None,
    ):
        self.repository = repository or LoyaltySettingsRepository()
        self.customer_repository = customer_repository or CustomerRepository()

    def get_settings(self) -> list[dict[str, Any]]:
        rows = self.repository.get_all()
        by_rank = {row["rank_level"]: row for row in rows}
        settings = []
        for rank in self.RANK_ORDER:
            row = by_rank.get(rank, {})
            settings.append(
                {
                    "rank_level": rank,
                    "rank_name": self.RANK_LABELS[rank],
                    "min_points": int(row.get("min_points", 0) or 0),
                    "discount_percent": Decimal(str(row.get("discount_percent", 0) or 0)),
                }
            )
        return settings

    def save_settings(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized = self._normalize_rows(rows)
        self.repository.save_many(normalized)
        self._recalculate_customer_ranks(normalized)
        return self.get_settings()

    def calculate_rank(self, points: int) -> str:
        points = max(0, int(points or 0))
        selected_rank = RANK_BRONZE
        for row in self.get_settings():
            if points >= int(row["min_points"]):
                selected_rank = str(row["rank_level"])
        return selected_rank

    def discount_for_rank(self, rank_level: str | None) -> Decimal:
        rank_level = rank_level or RANK_BRONZE
        for row in self.get_settings():
            if row["rank_level"] == rank_level:
                return Decimal(str(row["discount_percent"]))
        return Decimal("0")

    def _normalize_rows(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        by_rank = {str(row.get("rank_level")): row for row in rows}
        normalized = []
        last_points = 0
        for index, rank in enumerate(self.RANK_ORDER):
            row = by_rank.get(rank)
            if row is None:
                raise ValidationError(f"Thiếu cấu hình hạng {self.RANK_LABELS[rank]}")

            try:
                min_points = int(row.get("min_points", 0))
            except (TypeError, ValueError) as exc:
                raise ValidationError(f"Điểm tối thiểu hạng {self.RANK_LABELS[rank]} không hợp lệ") from exc

            try:
                discount = Decimal(str(row.get("discount_percent", 0)))
            except (InvalidOperation, TypeError, ValueError) as exc:
                raise ValidationError(f"Giảm giá hạng {self.RANK_LABELS[rank]} không hợp lệ") from exc

            if min_points < 0:
                raise ValidationError("Điểm tối thiểu không được âm")
            if index == 0 and min_points != 0:
                raise ValidationError("Hạng Đồng phải bắt đầu từ 0 điểm")
            if index > 0 and min_points <= last_points:
                raise ValidationError("Điểm tối thiểu phải tăng dần theo hạng")
            if discount < Decimal("0") or discount > Decimal("100"):
                raise ValidationError("Giảm giá phải nằm trong khoảng 0% đến 100%")

            normalized.append(
                {
                    "rank_level": rank,
                    "min_points": min_points,
                    "discount_percent": discount.quantize(Decimal("0.01")),
                }
            )
            last_points = min_points
        return normalized

    def _recalculate_customer_ranks(self, rows: list[dict[str, Any]]) -> None:
        by_rank = {row["rank_level"]: row for row in rows}
        self.customer_repository.recalculate_rank_levels(
            int(by_rank[RANK_SILVER]["min_points"]),
            int(by_rank[RANK_GOLD]["min_points"]),
            int(by_rank[RANK_DIAMOND]["min_points"]),
        )
