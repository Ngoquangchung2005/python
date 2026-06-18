import logging
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

from app.core.constants import APP_NAME
from app.utils.formatters import (
    format_currency_vnd,
    format_datetime,
    format_payment_method,
    format_rank,
)
from config import settings


def export_invoice_pdf(
    invoice_code: str,
    payment_method: str,
    total_amount,
    customer_money,
    change_money,
    cart: list[Any],
    cashier_name: str = "",
    sale_date: datetime | None = None,
    customer: Any = None,
    earned_points: int = 0,
    subtotal_amount=None,
    discount_amount=0,
    discount_percent=0,
    output_dir: str | Path | None = None,
    invoice_status: str = "paid",
    payment_reference: str | None = None,
    include_payment_qr: bool = False,
    **kwargs,
) -> str:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    settings.ensure_storage_dirs()
    sale_date = sale_date or datetime.now()
    customer = customer or kwargs.get("updated_customer")
    cashier_name = cashier_name or kwargs.get("cashier_name") or "Unknown"

    target_dir = (
        Path(output_dir)
        if output_dir is not None
        else settings.resolve_path(settings.STORAGE_INVOICE_DIR)
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    file_path = target_dir / f"{invoice_code}.pdf"

    font_name, bold_font_name = _register_fonts()
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="InvoiceTitle",
            parent=styles["Title"],
            fontName=bold_font_name,
            fontSize=16,
            leading=20,
            alignment=1,
        )
    )
    styles.add(
        ParagraphStyle(
            name="InvoiceNormal",
            parent=styles["Normal"],
            fontName=font_name,
            fontSize=10,
            leading=14,
        )
    )
    styles.add(
        ParagraphStyle(
            name="InvoiceBold",
            parent=styles["Normal"],
            fontName=bold_font_name,
            fontSize=10,
            leading=14,
        )
    )

    doc = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )

    elements = [
        Paragraph(APP_NAME, styles["InvoiceTitle"]),
        Spacer(1, 8),
        Paragraph(f"Ma hoa don: {invoice_code}", styles["InvoiceNormal"]),
        Paragraph(f"Nhan vien: {cashier_name}", styles["InvoiceNormal"]),
        Paragraph(f"Ngay ban: {format_datetime(sale_date)}", styles["InvoiceNormal"]),
        Paragraph(
            f"Phuong thuc thanh toan: {format_payment_method(payment_method)}",
            styles["InvoiceNormal"],
        ),
        Paragraph(
            f"Trang thai: {_format_invoice_status(invoice_status)}",
            styles["InvoiceBold"] if invoice_status == "pending" else styles["InvoiceNormal"],
        ),
        Spacer(1, 8),
    ]

    elements.extend(_customer_section(customer, earned_points, styles))
    elements.append(Spacer(1, 8))

    table_data = [["Ma SP", "Ten san pham", "Don gia", "SL", "Thanh tien"]]
    for item in cart:
        quantity = int(_get_value(item, "quantity", 0))
        price = _get_value(item, "price", 0)
        subtotal = _get_value(item, "subtotal", None)
        if subtotal is None:
            subtotal = _get_decimal(price) * quantity
        table_data.append(
            [
                str(_get_value(item, "product_code", "")),
                str(_get_value(item, "name", "")),
                format_currency_vnd(price),
                str(quantity),
                format_currency_vnd(subtotal),
            ]
        )

    product_table = Table(
        table_data,
        colWidths=[28 * mm, 62 * mm, 30 * mm, 16 * mm, 34 * mm],
        repeatRows=1,
    )
    product_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, 0), bold_font_name),
                ("FONTNAME", (0, 1), (-1, -1), font_name),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF7")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(product_table)
    elements.append(Spacer(1, 10))

    summary_rows = []
    if _get_decimal(discount_amount) > 0:
        summary_rows.extend(
            [
                ["Tam tinh", format_currency_vnd(subtotal_amount or total_amount)],
                [f"Giam gia hoi vien ({discount_percent}%)", f"-{format_currency_vnd(discount_amount)}"],
            ]
        )
    summary_rows.extend(
        [
            ["Tong tien", format_currency_vnd(total_amount)],
            ["Tien khach dua", format_currency_vnd(customer_money)],
            ["Tien thua", format_currency_vnd(change_money)],
        ]
    )
    summary_table = Table(summary_rows, colWidths=[120 * mm, 50 * mm])
    summary_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), bold_font_name),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("LINEABOVE", (0, 0), (-1, 0), 0.6, colors.black),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 12))

    if include_payment_qr:
        from app.utils.payment_qr import (
            build_local_qr_payload,
            fetch_vietqr_png,
            get_payment_account,
            make_qr_png_bytes,
        )

        account = get_payment_account()
        reference = (payment_reference or invoice_code).strip()
        elements.append(Paragraph("Thong tin chuyen khoan", styles["InvoiceBold"]))
        elements.append(Paragraph(f"Ngan hang: {account.display_bank}", styles["InvoiceNormal"]))
        elements.append(Paragraph(f"So tai khoan: {account.account_number}", styles["InvoiceNormal"]))
        elements.append(Paragraph(f"Chu tai khoan: {account.account_name}", styles["InvoiceNormal"]))
        elements.append(Paragraph(f"Noi dung: {reference}", styles["InvoiceBold"]))
        qr_data = fetch_vietqr_png(account, total_amount, reference)
        if qr_data is None:
            qr_data = make_qr_png_bytes(build_local_qr_payload(account, total_amount, reference))
        elements.append(Spacer(1, 8))
        elements.append(Image(BytesIO(qr_data), width=42 * mm, height=42 * mm))
        elements.append(Spacer(1, 8))

    footer = (
        "Phieu tam tinh dang cho thanh toan. Hoa don chi hoan tat sau khi tien vao tai khoan."
        if invoice_status == "pending"
        else "Cam on quy khach. Hen gap lai!"
    )
    elements.append(Paragraph(footer, styles["InvoiceNormal"]))

    doc.build(elements)
    return str(file_path)


def _customer_section(customer: Any, earned_points: int, styles) -> list[Any]:
    from reportlab.platypus import Paragraph

    normal_style = styles["InvoiceNormal"]
    if customer is None:
        return [Paragraph("Khach hang: Khach le", normal_style)]

    full_name = _get_value(customer, "full_name", "") or "Hoi vien"
    phone = _get_value(customer, "phone", "")
    rank_level = _get_value(customer, "rank_level", "")
    points = _get_value(customer, "points", 0)
    return [
        Paragraph(f"Hoi vien: {full_name}", normal_style),
        Paragraph(f"So dien thoai: {phone}", normal_style),
        Paragraph(f"Hang hoi vien: {format_rank(rank_level)}", normal_style),
        Paragraph(f"Diem cong hoa don nay: {earned_points}", normal_style),
        Paragraph(f"Tong diem hien tai: {points}", normal_style),
    ]


def _register_fonts() -> tuple[str, str]:
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    candidates = [
        (
            "Arial",
            "Arial-Bold",
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/arialbd.ttf"),
        ),
        (
            "DejaVuSans",
            "DejaVuSans-Bold",
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        ),
    ]

    for regular_name, bold_name, regular_path, bold_path in candidates:
        if regular_path.exists() and bold_path.exists():
            try:
                pdfmetrics.registerFont(TTFont(regular_name, str(regular_path)))
                pdfmetrics.registerFont(TTFont(bold_name, str(bold_path)))
                return regular_name, bold_name
            except (OSError, ValueError, KeyError) as exc:
                logger.debug("Không đăng ký được font %s: %s", regular_name, exc)
                continue

    return "Helvetica", "Helvetica-Bold"


def _format_invoice_status(status: str) -> str:
    labels = {
        "pending": "Cho thanh toan",
        "paid": "Da thanh toan",
        "cancelled": "Da huy",
    }
    return labels.get(status, status)


def _get_value(source: Any, field_name: str, default: Any = None) -> Any:
    if isinstance(source, dict):
        return source.get(field_name, default)
    return getattr(source, field_name, default)


def _get_decimal(value: Any):
    from decimal import Decimal, InvalidOperation

    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0")
