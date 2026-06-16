from __future__ import annotations

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.auth_service import AuthService


class AuthController(BaseController):
    def __init__(self, auth_service: AuthService | None = None):
        self.auth_service = auth_service or AuthService()

    def login(self, username: str, password: str) -> ControllerResponse:
        return self._handle(
            lambda: self.auth_service.login(username, password),
            "Login successful",
        )

    def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str,
        confirm_password: str,
    ) -> ControllerResponse:
        return self._handle(
            lambda: self.auth_service.change_password(
                user_id,
                current_password,
                new_password,
                confirm_password,
            ),
            "Đã đổi mật khẩu thành công",
        )

    def request_password_reset(self, email: str) -> ControllerResponse:
        return self._handle(
            lambda: self.auth_service.request_password_reset(email),
            "Đã gửi mật khẩu tạm thời về email",
        )
