from __future__ import annotations

import json
import logging
import threading
from datetime import datetime
from decimal import Decimal, InvalidOperation
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from config import settings

logger = logging.getLogger(__name__)


_SERVER_LOCK = threading.Lock()
_SERVER: ThreadingHTTPServer | None = None
_LOG_LOCK = threading.Lock()


def start_sepay_webhook_server() -> bool:
    global _SERVER

    if not settings.SEPAY_WEBHOOK_ENABLED:
        return False

    with _SERVER_LOCK:
        if _SERVER is not None:
            return True

        try:
            server = ThreadingHTTPServer(
                (settings.SEPAY_WEBHOOK_HOST, settings.SEPAY_WEBHOOK_PORT),
                _SepayWebhookHandler,
            )
        except OSError as exc:
            logger.warning(
                "Không khởi động được webhook server tại %s:%s: %s",
                settings.SEPAY_WEBHOOK_HOST,
                settings.SEPAY_WEBHOOK_PORT,
                exc,
            )
            return False

        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        _SERVER = server
        return True


def record_sepay_transaction(payload: dict[str, Any]) -> None:
    log_path = settings.resolve_path(settings.SEPAY_TRANSACTION_LOG)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "received_at": datetime.now().isoformat(timespec="seconds"),
        "payload": payload,
    }
    with _LOG_LOCK:
        with log_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry, ensure_ascii=False) + "\n")


def find_matching_sepay_transaction(reference: str, amount: Any) -> dict[str, Any] | None:
    reference = (reference or "").strip()
    if not reference:
        return None

    expected_amount = _to_decimal(amount)
    account_number = settings.PAYMENT_ACCOUNT_NUMBER.strip()

    for payload in reversed(_read_recent_payloads(limit=300)):
        if str(payload.get("transferType", "")).casefold() != "in":
            continue
        if account_number and str(payload.get("accountNumber", "")).strip() != account_number:
            continue
        if _to_decimal(payload.get("transferAmount")) != expected_amount:
            continue

        searchable_text = " ".join(
            str(payload.get(field, "") or "")
            for field in ("content", "code", "description", "referenceCode")
        )
        if reference.casefold() in searchable_text.casefold():
            return payload
    return None


def _read_recent_payloads(limit: int) -> list[dict[str, Any]]:
    log_path = settings.resolve_path(settings.SEPAY_TRANSACTION_LOG)
    if not log_path.exists():
        return []

    with _LOG_LOCK:
        lines = log_path.read_text(encoding="utf-8").splitlines()[-limit:]

    payloads = []
    for line in lines:
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        payload = entry.get("payload")
        if isinstance(payload, dict):
            payloads.append(payload)
    return payloads


def _to_decimal(value: Any) -> Decimal:
    try:
        return Decimal(str(value or 0)).quantize(Decimal("1"))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0")


class _SepayWebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802 - stdlib override
        if self.path.rstrip("/") != settings.SEPAY_WEBHOOK_PATH.rstrip("/"):
            self._write_json(404, {"success": False, "message": "Not found"})
            return

        if not self._is_authorized():
            self._write_json(401, {"success": False, "message": "Unauthorized"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        body = self.rfile.read(length)

        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._write_json(400, {"success": False, "message": "Invalid JSON"})
            return

        if not isinstance(payload, dict):
            self._write_json(400, {"success": False, "message": "Invalid payload"})
            return

        record_sepay_transaction(payload)
        self._write_json(200, {"success": True})

    def log_message(self, _format: str, *_args: Any) -> None:
        return

    def _is_authorized(self) -> bool:
        expected_key = settings.SEPAY_WEBHOOK_API_KEY.strip()
        if not expected_key:
            return True
        return self.headers.get("Authorization", "").strip() == f"Apikey {expected_key}"

    def _write_json(self, status_code: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
