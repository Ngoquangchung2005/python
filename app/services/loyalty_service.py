import logging
from decimal import Decimal

from app.core.constants import (
    POINT_AMOUNT_UNIT,
    RANK_BRONZE,
    RANK_DIAMOND,
    RANK_GOLD,
    RANK_SILVER,
)
from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.services.exceptions import NotFoundError
from app.services.helpers import to_decimal
from app.services.loyalty_settings_service import LoyaltySettingsService

logger = logging.getLogger(__name__)


class LoyaltyService:
    def __init__(
        self,
        customer_repository: CustomerRepository | None = None,
        settings_service: LoyaltySettingsService | None = None,
    ):
        self.customer_repository = customer_repository or CustomerRepository()
        self.settings_service = settings_service or LoyaltySettingsService()

    def calculate_earned_points(self, total_amount) -> int:
        amount = to_decimal(total_amount, "total_amount")
        if amount <= Decimal("0"):
            return 0
        return int(amount / Decimal(POINT_AMOUNT_UNIT))

    def calculate_rank(self, points) -> str:
        try:
            return self.settings_service.calculate_rank(int(points or 0))
        except (OSError, RuntimeError) as exc:
            logger.warning("Không đọc được cấu hình hạng, dùng mặc định: %s", exc)
            points = int(points or 0)
            if points >= 700:
                return RANK_DIAMOND
            if points >= 300:
                return RANK_GOLD
            if points >= 100:
                return RANK_SILVER
            return RANK_BRONZE

    def discount_for_rank(self, rank_level: str | None) -> Decimal:
        try:
            return self.settings_service.discount_for_rank(rank_level)
        except (OSError, RuntimeError) as exc:
            logger.warning("Không đọc được giảm giá cho hạng '%s', trả về 0%%: %s", rank_level, exc)
            return Decimal("0")

    def calculate_discount(self, total_amount, rank_level: str | None) -> tuple[Decimal, Decimal]:
        total = to_decimal(total_amount, "total_amount")
        percent = self.discount_for_rank(rank_level)
        if total <= Decimal("0") or percent <= Decimal("0"):
            return Decimal("0"), Decimal("0")
        discount = (total * percent / Decimal("100")).quantize(Decimal("1"))
        return discount, percent

    def apply_points_after_payment(
        self,
        customer_id: int,
        total_amount,
    ) -> Customer:
        customer = self.customer_repository.get_customer_by_id(customer_id)
        if customer is None:
            raise NotFoundError("Không tìm thấy hội viên")

        earned_points = self.calculate_earned_points(total_amount)
        new_points = int(customer.points or 0) + earned_points
        rank_level = self.calculate_rank(new_points)
        self.customer_repository.update_loyalty(customer_id, earned_points, total_amount, rank_level)

        updated_customer = self.customer_repository.get_customer_by_id(customer_id)
        if updated_customer is None:
            raise NotFoundError("Không tìm thấy hội viên sau khi cập nhật điểm")
        return updated_customer
