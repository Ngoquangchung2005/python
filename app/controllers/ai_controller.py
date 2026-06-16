from __future__ import annotations

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.ai_assistant_service import AIAssistantService


class AIController(BaseController):
    def __init__(
        self,
        ai_assistant_service: AIAssistantService | None = None,
    ):
        self.ai_assistant_service = ai_assistant_service or AIAssistantService()

    def ask(self, question: str) -> ControllerResponse:
        return self._handle(lambda: self.ai_assistant_service.ask(question))

    def get_business_snapshot(self) -> ControllerResponse:
        return self._handle(self.ai_assistant_service.get_business_snapshot)
