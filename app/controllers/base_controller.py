from dataclasses import dataclass
from typing import Any, Callable

from app.services.exceptions import ServiceError


@dataclass
class ControllerResponse:
    success: bool
    data: Any = None
    message: str = ""


class BaseController:
    def _success(self, data: Any = None, message: str = "") -> ControllerResponse:
        return ControllerResponse(success=True, data=data, message=message)

    def _failure(self, message: str, data: Any = None) -> ControllerResponse:
        return ControllerResponse(success=False, data=data, message=message)

    def _handle(
        self,
        action: Callable[[], Any],
        success_message: str = "",
    ) -> ControllerResponse:
        try:
            return self._success(action(), success_message)
        except (ServiceError, ValueError) as exc:
            return self._failure(str(exc))
        except Exception as exc:
            return self._failure(f"Lỗi không xác định: {exc}")
