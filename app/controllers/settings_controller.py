from __future__ import annotations

from typing import Any

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.loyalty_settings_service import LoyaltySettingsService


class SettingsController(BaseController):
    def __init__(self, loyalty_settings_service: LoyaltySettingsService | None = None):
        self.loyalty_settings_service = loyalty_settings_service or LoyaltySettingsService()

    def get_loyalty_settings(self) -> ControllerResponse:
        return self._handle(self.loyalty_settings_service.get_settings)

    def save_loyalty_settings(self, rows: list[dict[str, Any]]) -> ControllerResponse:
        return self._handle(
            lambda: self.loyalty_settings_service.save_settings(rows),
            "Đã lưu cấu hình hội viên",
        )
