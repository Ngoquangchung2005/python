from __future__ import annotations

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.employee_service import EmployeeService


class EmployeeController(BaseController):
    def __init__(self, employee_service: EmployeeService | None = None):
        self.employee_service = employee_service or EmployeeService()

    def get_all(self) -> ControllerResponse:
        return self._handle(self.employee_service.get_all_users)

    def create(self, username: str, password: str, full_name: str, role: str, email: str = "") -> ControllerResponse:
        return self._handle(
            lambda: self.employee_service.create_user(username, password, full_name, role, email),
            "Tạo tài khoản nhân viên thành công",
        )

    def update(self, user_id: int, full_name: str, role: str, password: str = "", email: str = "") -> ControllerResponse:
        return self._handle(
            lambda: self.employee_service.update_user(user_id, full_name, role, password, email),
            "Cập nhật tài khoản thành công",
        )

    def delete(self, user_id: int, current_user_id: int | None = None) -> ControllerResponse:
        return self._handle(
            lambda: self.employee_service.delete_user(user_id, current_user_id),
            "Xóa tài khoản thành công",
        )
