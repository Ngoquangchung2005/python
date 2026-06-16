from __future__ import annotations

import json
import time
import unicodedata
import urllib.error
import urllib.request
from typing import Any

from app.repositories.ai_assistant_repository import AIAssistantRepository
from app.services.exceptions import ValidationError
from config import settings


class OpenRouterClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
        timeout: int | None = None,
    ):
        self.api_key = api_key if api_key is not None else settings.OPENROUTER_API_KEY
        self.model = model or settings.OPENROUTER_MODEL
        self.base_url = (base_url or settings.OPENROUTER_BASE_URL).rstrip("/")
        self.timeout = timeout or settings.OPENROUTER_TIMEOUT_SECONDS

    def chat(self, messages: list[dict[str, str]], max_tokens: int | None = None, temperature: float = 0.2) -> str:
        if not self.api_key:
            raise ValidationError("Chưa cấu hình OPENROUTER_API_KEY trong file .env")

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens or settings.OPENROUTER_MAX_TOKENS,
            "temperature": temperature,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-Title": settings.OPENROUTER_APP_NAME,
        }
        if settings.OPENROUTER_SITE_URL:
            headers["HTTP-Referer"] = settings.OPENROUTER_SITE_URL

        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise ValidationError(f"OpenRouter trả về lỗi {exc.code}: {self._extract_error_message(detail)}") from exc
        except urllib.error.URLError as exc:
            raise ValidationError(f"Không kết nối được OpenRouter: {exc.reason}") from exc
        except TimeoutError as exc:
            raise ValidationError("OpenRouter phản hồi quá lâu, vui lòng thử lại") from exc

        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise ValidationError("OpenRouter trả về dữ liệu không hợp lệ") from exc

    def _extract_error_message(self, detail: str) -> str:
        if not detail:
            return "Không có thông tin lỗi"
        try:
            payload = json.loads(detail)
        except json.JSONDecodeError:
            return detail[:300]

        error = payload.get("error")
        if isinstance(error, dict):
            return str(error.get("message") or error)
        return str(error or payload)[:300]


class AIAssistantService:
    _snapshot_cache: dict[str, tuple[float, dict[str, Any]]] = {}

    def __init__(
        self,
        assistant_repository: AIAssistantRepository | None = None,
        openrouter_client: OpenRouterClient | None = None,
    ):
        self.assistant_repository = assistant_repository or AIAssistantRepository()
        self.openrouter_client = openrouter_client or OpenRouterClient()

    def get_business_snapshot(self) -> dict[str, Any]:
        cache_seconds = max(0, settings.AI_ASSISTANT_CACHE_SECONDS)
        cache_key = f"{self.assistant_repository.__class__.__module__}.{self.assistant_repository.__class__.__qualname__}"
        cached = self._snapshot_cache.get(cache_key)
        now = time.monotonic()
        if cached and cache_seconds > 0 and now - cached[0] <= cache_seconds:
            return cached[1]

        snapshot = self.assistant_repository.fetch_business_snapshot()
        self._snapshot_cache[cache_key] = (now, snapshot)
        return snapshot

    def ask(self, question: str) -> dict[str, Any]:
        question = (question or "").strip()
        if not question:
            raise ValidationError("Vui lòng nhập câu hỏi cho AI Assistant")

        snapshot = self.get_business_snapshot()
        if settings.AI_ASSISTANT_LOCAL_FIRST:
            local_answer = self._try_answer_locally(question, snapshot)
            if local_answer:
                return {
                    "question": question,
                    "answer": local_answer,
                    "context": snapshot,
                    "model": "MySQL nhanh",
                }

        answer = self.openrouter_client.chat(self._messages(question, snapshot))
        return {
            "question": question,
            "answer": answer,
            "context": snapshot,
            "model": self.openrouter_client.model,
        }

    def _messages(self, question: str, snapshot: dict[str, Any]) -> list[dict[str, str]]:
        context_json = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
        return [
            {
                "role": "system",
                "content": (
                    "Bạn là AI Assistant cho phần mềm POS siêu thị mini. "
                    "Chỉ trả lời dựa trên dữ liệu MySQL đã được cung cấp trong JSON. "
                    "Không bịa số liệu, không tự giả định bảng/cột khác. "
                    "Nếu dữ liệu không đủ để kết luận, hãy nói rõ. "
                    "Trả lời tiếng Việt, ngắn gọn, có số liệu cụ thể và gợi ý hành động khi phù hợp."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Câu hỏi người dùng: {question}\n\n"
                    "Dữ liệu MySQL tổng hợp dạng JSON:\n"
                    f"{context_json}"
                ),
            },
        ]

    def _try_answer_locally(self, question: str, snapshot: dict[str, Any]) -> str | None:
        normalized_question = _normalize_text(question)
        if self._is_top_product_question(normalized_question):
            return self._format_top_products(snapshot.get("top_products") or [])
        if self._is_top_customer_question(normalized_question):
            return self._format_top_customers(snapshot.get("top_customers") or [])
        if self._is_restock_question(normalized_question):
            return self._format_restock_candidates(snapshot.get("restock_candidates") or [])
        if self._is_summary_question(normalized_question):
            return self._format_summary(snapshot.get("summary") or {})
        return None

    def _is_top_product_question(self, question: str) -> bool:
        return "san pham" in question and ("ban chay" in question or "top" in question or "doanh thu" in question)

    def _is_top_customer_question(self, question: str) -> bool:
        return ("hoi vien" in question or "khach hang" in question) and (
            "chi tieu" in question or "mua nhieu" in question or "tieu nhieu" in question
        )

    def _is_restock_question(self, question: str) -> bool:
        return "san pham" in question and (
            "nhap them" in question or "nhap hang" in question or "ton kho" in question or "sap het" in question
        )

    def _is_summary_question(self, question: str) -> bool:
        return "tong quan" in question or "hom nay" in question or "doanh thu" in question

    def _format_top_products(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "Chưa có dữ liệu sản phẩm bán chạy."

        lines = ["Top sản phẩm bán chạy:"]
        for index, item in enumerate(rows[:10], 1):
            lines.append(
                f"{index}. {item.get('product_name') or item.get('product_code')}: "
                f"đã bán {_format_number(item.get('sold_quantity'))}, "
                f"doanh thu {_format_vnd(item.get('revenue'))}, "
                f"tồn {_format_number(item.get('current_quantity'))}."
            )
        return "\n".join(lines)

    def _format_top_customers(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "Chưa có dữ liệu hội viên/khách hàng chi tiêu."

        lines = ["Hội viên chi tiêu nhiều nhất:"]
        for index, item in enumerate(rows[:10], 1):
            lines.append(
                f"{index}. {item.get('full_name') or 'Khách hàng'}"
                f" ({item.get('phone') or 'chưa có SĐT'}): "
                f"{_format_vnd(item.get('total_spent'))}, "
                f"{_format_number(item.get('invoice_count'))} hóa đơn."
            )
        return "\n".join(lines)

    def _format_restock_candidates(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "Hiện chưa có sản phẩm cần nhập thêm theo tồn kho và tốc độ bán gần đây."

        lines = ["Sản phẩm nên nhập thêm:"]
        for index, item in enumerate(rows[:10], 1):
            lines.append(
                f"{index}. {item.get('product_name') or item.get('product_code')}: "
                f"tồn {_format_number(item.get('current_quantity'))}, "
                f"tối thiểu {_format_number(item.get('min_quantity'))}, "
                f"đã bán 30 ngày {_format_number(item.get('sold_recent'))}, "
                f"đề xuất nhập {_format_number(item.get('suggested_import'))}. "
                f"Lý do: {item.get('reason') or 'cần kiểm tra tồn kho'}."
            )
        return "\n".join(lines)

    def _format_summary(self, summary: dict[str, Any]) -> str:
        if not summary:
            return "Chưa có dữ liệu tổng quan."

        return (
            "Tổng quan hiện tại:\n"
            f"- Hóa đơn: {_format_number(summary.get('invoice_count'))}\n"
            f"- Doanh thu: {_format_vnd(summary.get('total_revenue'))}\n"
            f"- Giá trị trung bình/hóa đơn: {_format_vnd(summary.get('average_invoice_value'))}\n"
            f"- Sản phẩm đang bán: {_format_number(summary.get('active_products'))}\n"
            f"- Sản phẩm sắp hết: {_format_number(summary.get('low_stock_products'))}\n"
            f"- Hội viên hoạt động: {_format_number(summary.get('active_customers'))}"
        )


def _normalize_text(value: str) -> str:
    text = unicodedata.normalize("NFD", value or "")
    text = "".join(char for char in text if unicodedata.category(char) != "Mn")
    return text.replace("đ", "d").replace("Đ", "D").lower()


def _format_number(value: Any) -> str:
    try:
        return f"{int(float(value or 0)):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "0"


def _format_vnd(value: Any) -> str:
    return f"{_format_number(value)} VND"
