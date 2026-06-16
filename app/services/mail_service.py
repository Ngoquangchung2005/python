from __future__ import annotations

import smtplib
from email.message import EmailMessage

from config import settings

from app.services.exceptions import ValidationError


class MailService:
    def send_password_reset_email(
        self,
        to_email: str,
        full_name: str,
        username: str,
        temporary_password: str,
    ) -> None:
        self._ensure_configured()

        message = EmailMessage()
        message["Subject"] = "SuperPOS - Mật khẩu tạm thời"
        message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
        message["To"] = to_email
        message.set_content(
            "\n".join(
                [
                    f"Xin chào {full_name or username},",
                    "",
                    "Bạn vừa yêu cầu đặt lại mật khẩu cho tài khoản SuperPOS.",
                    f"Tài khoản: {username}",
                    f"Mật khẩu tạm thời: {temporary_password}",
                    "",
                    "Vui lòng đăng nhập bằng mật khẩu tạm thời này và đổi lại mật khẩu mới ngay trong Dashboard.",
                    "",
                    "Nếu bạn không yêu cầu thao tác này, hãy liên hệ quản trị viên.",
                ]
            )
        )

        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as smtp:
                smtp.starttls()
                smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                smtp.send_message(message)
        except (OSError, smtplib.SMTPException) as exc:
            raise ValidationError(f"Không gửi được email đặt lại mật khẩu: {exc}") from exc

    def _ensure_configured(self) -> None:
        missing = [
            name
            for name, value in {
                "SMTP_USERNAME": settings.SMTP_USERNAME,
                "SMTP_PASSWORD": settings.SMTP_PASSWORD,
                "SMTP_FROM_EMAIL": settings.SMTP_FROM_EMAIL,
            }.items()
            if not value
        ]
        if missing:
            raise ValidationError(
                "Chưa cấu hình Gmail SMTP trong file .env: " + ", ".join(missing)
            )
