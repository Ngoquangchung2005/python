from __future__ import annotations

import csv
import html
import zipfile
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from config import settings

from app.repositories.report_repository import ReportRepository
from app.services.exceptions import NotFoundError, ValidationError
from app.services.loyalty_service import LoyaltyService


class ReportService:
    def __init__(self, report_repository: ReportRepository | None = None):
        self.report_repository = report_repository or ReportRepository()

    def get_revenue_by_day(self):
        import numpy as np

        df = self.report_repository.fetch_invoices()
        if df.empty:
            return df

        df["created_at"] = self._to_datetime(df["created_at"])
        df["date"] = df["created_at"].dt.date
        df["total_amount"] = df["total_amount"].astype(float)

        result = (
            df.groupby("date", as_index=False)
            .agg(revenue=("total_amount", "sum"), invoice_count=("id", "count"))
            .sort_values("date")
        )
        result.attrs["total_revenue"] = float(np.sum(result["revenue"]))
        result.attrs["average_revenue"] = float(np.mean(result["revenue"]))
        return result

    def get_top_selling_products(self):
        df = self.report_repository.fetch_sales_details()
        if df.empty:
            return df

        df["quantity"] = df["quantity"].astype(int)
        df["subtotal"] = df["subtotal"].astype(float)
        return (
            df.groupby(["product_id", "product_code", "product_name"], as_index=False)
            .agg(total_quantity=("quantity", "sum"), revenue=("subtotal", "sum"))
            .sort_values("total_quantity", ascending=False)
            .head(5)
        )

    def get_product_count_by_category(self):
        df = self.report_repository.fetch_products_with_categories()
        if df.empty:
            return df

        df["category_name"] = df["category_name"].fillna("Uncategorized")
        return (
            df.groupby("category_name", as_index=False)
            .agg(product_count=("id", "count"))
            .sort_values("product_count", ascending=False)
        )

    def get_profit_report(self):
        df = self.report_repository.fetch_sales_details()
        if df.empty:
            return df

        df["created_at"] = self._to_datetime(df["created_at"])
        df["date"] = df["created_at"].dt.date
        df["quantity"] = df["quantity"].astype(int)
        df["price"] = df["price"].astype(float)
        df["cost_price"] = df["cost_price"].fillna(0).astype(float)
        df["estimated_profit"] = (df["price"] - df["cost_price"]) * df["quantity"]
        return (
            df.groupby("date", as_index=False)
            .agg(estimated_profit=("estimated_profit", "sum"))
            .sort_values("date")
        )

    def get_customer_rank_report(self):
        df = self.report_repository.fetch_customers()
        if df.empty:
            return df

        return (
            df.groupby("rank_level", as_index=False)
            .agg(customer_count=("id", "count"))
            .sort_values("customer_count", ascending=False)
        )

    def get_top_customers(self):
        df = self.report_repository.fetch_customers()
        if df.empty:
            return df

        df["total_spent"] = df["total_spent"].astype(float)
        return (
            df.sort_values("total_spent", ascending=False)
            .head(5)[["id", "phone", "full_name", "rank_level", "total_spent"]]
        )

    def get_member_vs_guest_revenue(self):
        df = self.report_repository.fetch_invoices()
        if df.empty:
            return df

        import pandas as pd

        df["customer_type"] = df["customer_id"].apply(
            lambda value: "Member" if pd.notna(value) else "Guest"
        )
        df["total_amount"] = df["total_amount"].astype(float)
        return (
            df.groupby("customer_type", as_index=False)
            .agg(revenue=("total_amount", "sum"), invoice_count=("id", "count"))
            .sort_values("revenue", ascending=False)
        )

    def get_recent_invoices(self, limit: int = 8):
        df = self.report_repository.fetch_recent_invoices(limit)
        if df.empty:
            return df

        df["total_amount"] = df["total_amount"].astype(float)
        for column in ["subtotal_amount", "discount_amount", "discount_percent"]:
            if column in df.columns:
                df[column] = df[column].fillna(0).astype(float)
        df["created_at"] = self._to_datetime(df["created_at"])
        return df

    def get_invoice_details(self, invoice_id: int) -> list[dict[str, Any]]:
        if not invoice_id:
            raise ValidationError("Mã hóa đơn không hợp lệ")

        details = self.report_repository.fetch_invoice_details(invoice_id)
        return [
            {
                "product_id": item.get("product_id"),
                "product_code": item.get("product_code") or "",
                "name": item.get("name") or "",
                "price": self._to_decimal(item.get("price")),
                "quantity": int(item.get("quantity") or 0),
                "subtotal": self._to_decimal(item.get("subtotal")),
            }
            for item in details
        ]

    def export_invoices_csv(
        self,
        invoices: list[dict[str, Any]],
        output_dir: str | Path | None = None,
    ) -> str:
        if not invoices:
            raise ValidationError("Không có hóa đơn để xuất")

        target_dir = (
            Path(output_dir)
            if output_dir is not None
            else settings.resolve_path(settings.STORAGE_REPORT_DIR)
        )
        target_dir.mkdir(parents=True, exist_ok=True)
        file_path = target_dir / f"danh_sach_hoa_don_{datetime.now():%Y%m%d_%H%M%S}.csv"

        with file_path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(
                [
                    "Mã hóa đơn",
                    "Khách hàng",
                    "Số điện thoại",
                    "Thu ngân",
                    "Tạm tính",
                    "Giảm giá",
                    "% giảm",
                    "Tổng tiền",
                    "Thanh toán",
                    "Trạng thái",
                    "Thời gian",
                ]
            )
            for invoice in invoices:
                writer.writerow(
                    [
                        invoice.get("invoice_code", ""),
                        invoice.get("customer_name", "Khách lẻ") or "Khách lẻ",
                        invoice.get("customer_phone", "") or "",
                        invoice.get("staff_name", "") or "",
                        str(int(self._to_decimal(invoice.get("subtotal_amount") or invoice.get("total_amount")))),
                        str(int(self._to_decimal(invoice.get("discount_amount")))),
                        str(self._to_decimal(invoice.get("discount_percent"))),
                        str(int(self._to_decimal(invoice.get("total_amount")))),
                        self._payment_text(invoice.get("payment_method")),
                        self._status_text(invoice.get("status")),
                        self._datetime_text(invoice.get("created_at")),
                    ]
                )

        return str(file_path)

    def export_summary_report_csv(
        self,
        report_data: dict[str, Any],
        output_dir: str | Path | None = None,
    ) -> str:
        sections = self._build_summary_sections(report_data)
        target_dir = self._report_output_dir(output_dir)
        file_path = target_dir / f"bao_cao_tong_hop_{datetime.now():%Y%m%d_%H%M%S}.csv"

        with file_path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["BÁO CÁO TỔNG HỢP"])
            writer.writerow(["Thời gian xuất", self._datetime_text(datetime.now())])
            writer.writerow([])

            for title, headers, rows in sections:
                writer.writerow([title])
                if headers:
                    writer.writerow(headers)
                writer.writerows(rows)
                writer.writerow([])

        return str(file_path)

    def export_summary_report_xlsx(
        self,
        report_data: dict[str, Any],
        output_dir: str | Path | None = None,
    ) -> str:
        sections = self._build_summary_sections(report_data)
        target_dir = self._report_output_dir(output_dir)
        file_path = target_dir / f"bao_cao_tong_hop_{datetime.now():%Y%m%d_%H%M%S}.xlsx"
        self._write_xlsx(file_path, sections)
        return str(file_path)

    def export_invoice_pdf(self, invoice_id: int) -> str:
        header = self.report_repository.fetch_invoice_pdf_header(invoice_id)
        if not header:
            raise NotFoundError("Không tìm thấy hóa đơn")

        details = self.report_repository.fetch_invoice_pdf_details(invoice_id)
        if not details:
            raise ValidationError("Hóa đơn không có sản phẩm để in")

        detail_subtotal = sum(
            (self._to_decimal(item.get("subtotal")) for item in details),
            Decimal("0"),
        )
        subtotal_amount = self._to_decimal(header.get("subtotal_amount"))
        total_amount = self._to_decimal(header.get("total_amount"))
        if subtotal_amount <= Decimal("0"):
            subtotal_amount = detail_subtotal or total_amount
        customer_money = self._to_decimal(header.get("customer_money") or total_amount)
        change_money = self._to_decimal(header.get("change_money"))
        discount_amount = self._to_decimal(header.get("discount_amount"))
        discount_percent = self._to_decimal(header.get("discount_percent"))
        if discount_amount <= Decimal("0") and subtotal_amount > total_amount:
            discount_amount = subtotal_amount - total_amount
        if discount_percent <= Decimal("0") and subtotal_amount > 0 and discount_amount > 0:
            discount_percent = (discount_amount * Decimal("100") / subtotal_amount).quantize(Decimal("0.01"))

        customer = None
        earned_points = 0
        if header.get("customer_id") is not None:
            customer = {
                "full_name": header.get("customer_full_name") or "Hội viên",
                "phone": header.get("customer_phone") or "",
                "rank_level": header.get("customer_rank_level") or "",
                "points": header.get("customer_points") or 0,
            }
            earned_points = LoyaltyService().calculate_earned_points(total_amount)

        try:
            from app.utils.invoice_pdf import export_invoice_pdf
        except ModuleNotFoundError as exc:
            raise ValidationError("Thiếu thư viện reportlab để tạo PDF hóa đơn") from exc

        return export_invoice_pdf(
            invoice_code=str(header.get("invoice_code", "")),
            payment_method=str(header.get("payment_method", "cash")),
            total_amount=total_amount,
            customer_money=customer_money,
            change_money=change_money,
            cart=details,
            cashier_name=str(header.get("cashier_name") or "Unknown"),
            sale_date=header.get("created_at"),
            customer=customer,
            earned_points=earned_points,
            subtotal_amount=subtotal_amount,
            discount_amount=discount_amount,
            discount_percent=discount_percent,
            invoice_status=str(header.get("status") or "paid"),
            payment_reference=str(header.get("invoice_code", "")),
            include_payment_qr=(
                str(header.get("status") or "") == "pending"
                and str(header.get("payment_method") or "") == "bank_transfer"
            ),
        )

    def plot_dataframe(
        self,
        df,
        x_column: str,
        y_column: str,
        title: str,
        chart_type: str = "bar",
    ) -> None:
        if df.empty:
            raise ValueError("Chưa có dữ liệu thống kê")

        import matplotlib.pyplot as plt

        plt.figure(figsize=(9, 5))
        if chart_type == "line":
            plt.plot(df[x_column], df[y_column], marker="o")
        else:
            plt.bar(df[x_column].astype(str), df[y_column])
        plt.title(title)
        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.show()

    def get_dashboard_metrics(self) -> dict[str, Any]:
        invoices = self.report_repository.fetch_invoices()
        products = self.report_repository.fetch_products_with_categories()
        customers = self.report_repository.fetch_customers()

        total_revenue = 0.0 if invoices.empty else float(
            invoices["total_amount"].astype(float).sum()
        )
        low_stock_count = 0 if products.empty else int(
            (products["quantity"] <= products["min_quantity"]).sum()
        )
        active_product_count = 0 if products.empty else int(
            (products["status"] == "active").sum()
        )

        if customers.empty:
            total_customers = 0
            new_customers_this_month = 0
            gold_diamond_count = 0
        else:
            created_at = self._to_datetime(customers["created_at"])
            now = created_at.max()
            total_customers = int((customers["status"] == "active").sum())
            if now is None or now != now:
                new_customers_this_month = 0
            else:
                new_customers_this_month = int(
                    (
                        (created_at.dt.year == now.year)
                        & (created_at.dt.month == now.month)
                        & (customers["status"] == "active")
                    ).sum()
                )
            gold_diamond_count = int(
                (
                    customers["rank_level"].isin(["gold", "diamond"])
                    & (customers["status"] == "active")
                ).sum()
            )

        return {
            "active_product_count": active_product_count,
            "invoice_count": 0 if invoices.empty else len(invoices),
            "total_revenue": total_revenue,
            "low_stock_count": low_stock_count,
            "total_customers": total_customers,
            "new_customers_this_month": new_customers_this_month,
            "gold_diamond_customers": gold_diamond_count,
        }

    def _build_summary_sections(
        self,
        report_data: dict[str, Any],
    ) -> list[tuple[str, list[str], list[list[str]]]]:
        if not isinstance(report_data, dict):
            raise ValidationError("Dữ liệu báo cáo không hợp lệ")

        filters = report_data.get("filters") or {}
        metrics = report_data.get("metrics") or {}
        revenue_rows = self._list_rows(report_data.get("revenue_rows"))
        profit_rows = self._list_rows(report_data.get("profit_rows"))
        top_products = self._list_rows(report_data.get("top_products"))
        category_rows = self._list_rows(report_data.get("category_rows"))
        top_customers = self._list_rows(report_data.get("top_customers"))
        member_guest_rows = self._list_rows(report_data.get("member_guest_rows"))
        invoice_rows = self._list_rows(report_data.get("invoice_rows"))

        total_revenue = self._to_decimal(metrics.get("total_revenue"))
        order_count = int(self._to_decimal(metrics.get("invoice_count")))
        estimated_profit = sum(
            (self._to_decimal(row.get("estimated_profit")) for row in profit_rows),
            Decimal("0"),
        )
        average_order = total_revenue / order_count if order_count else Decimal("0")
        top_product_name = top_products[0].get("product_name", "-") if top_products else "-"
        member_revenue = self._member_revenue(member_guest_rows)
        member_guest_total = sum(
            (self._to_decimal(row.get("revenue")) for row in member_guest_rows),
            Decimal("0"),
        )
        member_rate = (
            member_revenue * Decimal("100") / member_guest_total
            if member_guest_total
            else Decimal("0")
        )

        sections: list[tuple[str, list[str], list[list[str]]]] = [
            (
                "Tổng quan",
                ["Chỉ tiêu", "Giá trị"],
                [
                    ["Từ ngày", str(filters.get("from_date") or "")],
                    ["Đến ngày", str(filters.get("to_date") or "")],
                    ["Loại báo cáo", str(filters.get("report_type") or "")],
                    ["Danh mục", str(filters.get("category") or "")],
                    ["Doanh thu", self._money_text(total_revenue)],
                    ["Lợi nhuận ước tính", self._money_text(estimated_profit)],
                    ["Đơn hàng", str(order_count)],
                    ["Giá trị trung bình / đơn", self._money_text(average_order)],
                    ["Sản phẩm bán chạy nhất", str(top_product_name or "-")],
                    ["Tỷ trọng doanh thu hội viên", f"{float(member_rate):.1f}%"],
                    ["Sản phẩm đang bán", str(int(self._to_decimal(metrics.get("active_product_count"))))],
                    ["Sản phẩm sắp hết hàng", str(int(self._to_decimal(metrics.get("low_stock_count"))))],
                    ["Tổng hội viên", str(int(self._to_decimal(metrics.get("total_customers"))))],
                    ["Hội viên mới trong tháng", str(int(self._to_decimal(metrics.get("new_customers_this_month"))))],
                    ["Hội viên vàng / kim cương", str(int(self._to_decimal(metrics.get("gold_diamond_customers"))))],
                ],
            ),
            (
                "Doanh thu theo ngày",
                ["Ngày", "Số hóa đơn", "Doanh thu"],
                [
                    [
                        self._date_text(row.get("date")),
                        str(int(self._to_decimal(row.get("invoice_count")))),
                        self._money_text(row.get("revenue")),
                    ]
                    for row in revenue_rows
                ],
            ),
            (
                "Lợi nhuận ước tính",
                ["Ngày", "Lợi nhuận ước tính"],
                [
                    [
                        self._date_text(row.get("date")),
                        self._money_text(row.get("estimated_profit")),
                    ]
                    for row in profit_rows
                ],
            ),
            (
                "Sản phẩm bán chạy",
                ["Mã SP", "Sản phẩm", "Số lượng bán", "Doanh thu"],
                [
                    [
                        str(row.get("product_code") or ""),
                        str(row.get("product_name") or ""),
                        str(int(self._to_decimal(row.get("total_quantity")))),
                        self._money_text(row.get("revenue")),
                    ]
                    for row in top_products
                ],
            ),
            (
                "Sản phẩm theo danh mục",
                ["Danh mục", "Số sản phẩm"],
                [
                    [
                        str(row.get("category_name") or "Khác"),
                        str(int(self._to_decimal(row.get("product_count")))),
                    ]
                    for row in category_rows
                ],
            ),
            (
                "Hội viên và khách lẻ",
                ["Nhóm khách", "Doanh thu", "Số hóa đơn"],
                [
                    [
                        self._customer_type_text(row.get("customer_type")),
                        self._money_text(row.get("revenue")),
                        str(int(self._to_decimal(row.get("invoice_count")))),
                    ]
                    for row in member_guest_rows
                ],
            ),
            (
                "Khách hàng chi tiêu cao",
                ["Mã KH", "Số điện thoại", "Khách hàng", "Hạng", "Tổng chi"],
                [
                    [
                        str(row.get("id") or ""),
                        str(row.get("phone") or ""),
                        str(row.get("full_name") or ""),
                        str(row.get("rank_level") or ""),
                        self._money_text(row.get("total_spent")),
                    ]
                    for row in top_customers
                ],
            ),
            (
                "Hóa đơn gần đây",
                [
                    "Mã hóa đơn",
                    "Khách hàng",
                    "Số điện thoại",
                    "Thu ngân",
                    "Tạm tính",
                    "Giảm giá",
                    "% giảm",
                    "Tổng tiền",
                    "Thanh toán",
                    "Trạng thái",
                    "Thời gian",
                ],
                [
                    [
                        str(row.get("invoice_code") or ""),
                        str(row.get("customer_name") or "Khách lẻ"),
                        str(row.get("customer_phone") or ""),
                        str(row.get("staff_name") or ""),
                        self._money_text(row.get("subtotal_amount") or row.get("total_amount")),
                        self._money_text(row.get("discount_amount")),
                        str(self._to_decimal(row.get("discount_percent"))),
                        self._money_text(row.get("total_amount")),
                        self._payment_text(row.get("payment_method")),
                        self._status_text(row.get("status")),
                        self._datetime_text(row.get("created_at")),
                    ]
                    for row in invoice_rows
                ],
            ),
        ]

        return sections

    def _report_output_dir(self, output_dir: str | Path | None) -> Path:
        target_dir = (
            Path(output_dir)
            if output_dir is not None
            else settings.resolve_path(settings.STORAGE_REPORT_DIR)
        )
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir

    def _write_xlsx(
        self,
        file_path: Path,
        sections: list[tuple[str, list[str], list[list[str]]]],
    ) -> None:
        sheet_names = self._unique_sheet_names([section[0] for section in sections])

        with zipfile.ZipFile(file_path, "w", zipfile.ZIP_DEFLATED) as workbook:
            workbook.writestr("[Content_Types].xml", self._xlsx_content_types(len(sections)))
            workbook.writestr("_rels/.rels", self._xlsx_root_relationships())
            workbook.writestr("xl/workbook.xml", self._xlsx_workbook(sheet_names))
            workbook.writestr("xl/_rels/workbook.xml.rels", self._xlsx_workbook_relationships(len(sections)))
            for index, section in enumerate(sections, start=1):
                title, headers, rows = section
                workbook.writestr(
                    f"xl/worksheets/sheet{index}.xml",
                    self._xlsx_worksheet(title, headers, rows),
                )

    def _xlsx_content_types(self, sheet_count: int) -> str:
        sheet_overrides = "".join(
            (
                f'<Override PartName="/xl/worksheets/sheet{index}.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            )
            for index in range(1, sheet_count + 1)
        )
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            f"{sheet_overrides}"
            "</Types>"
        )

    def _xlsx_root_relationships(self) -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/>'
            "</Relationships>"
        )

    def _xlsx_workbook(self, sheet_names: list[str]) -> str:
        sheets = "".join(
            (
                f'<sheet name="{self._xml_text(name)}" sheetId="{index}" r:id="rId{index}"/>'
            )
            for index, name in enumerate(sheet_names, start=1)
        )
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f"<sheets>{sheets}</sheets>"
            "</workbook>"
        )

    def _xlsx_workbook_relationships(self, sheet_count: int) -> str:
        relationships = "".join(
            (
                f'<Relationship Id="rId{index}" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                f'Target="worksheets/sheet{index}.xml"/>'
            )
            for index in range(1, sheet_count + 1)
        )
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f"{relationships}"
            "</Relationships>"
        )

    def _xlsx_worksheet(self, title: str, headers: list[str], rows: list[list[str]]) -> str:
        table_rows = [[title], headers, *rows] if headers else [[title], *rows]
        xml_rows = []
        for row_index, row in enumerate(table_rows, start=1):
            cells = "".join(
                self._xlsx_cell(row_index, column_index, value)
                for column_index, value in enumerate(row, start=1)
            )
            xml_rows.append(f'<row r="{row_index}">{cells}</row>')
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f"<sheetData>{''.join(xml_rows)}</sheetData>"
            "</worksheet>"
        )

    def _xlsx_cell(self, row_index: int, column_index: int, value: Any) -> str:
        cell_ref = f"{self._xlsx_column_name(column_index)}{row_index}"
        text = self._xml_text(value)
        return f'<c r="{cell_ref}" t="inlineStr"><is><t>{text}</t></is></c>'

    def _xlsx_column_name(self, column_index: int) -> str:
        result = ""
        number = column_index
        while number:
            number, remainder = divmod(number - 1, 26)
            result = chr(65 + remainder) + result
        return result

    def _unique_sheet_names(self, titles: list[str]) -> list[str]:
        used: set[str] = set()
        names: list[str] = []
        for title in titles:
            base = self._safe_sheet_name(title)
            name = base
            counter = 2
            while name.casefold() in used:
                suffix = f" {counter}"
                name = f"{base[:31 - len(suffix)]}{suffix}"
                counter += 1
            used.add(name.casefold())
            names.append(name)
        return names

    def _safe_sheet_name(self, value: Any) -> str:
        name = str(value or "Sheet").strip()
        for character in "[]:*?/\\":
            name = name.replace(character, " ")
        return (name or "Sheet")[:31]

    def _xml_text(self, value: Any) -> str:
        return html.escape(str(value or ""), quote=True)

    def _list_rows(self, rows: Any) -> list[dict[str, Any]]:
        if rows is None:
            return []
        if hasattr(rows, "to_dict"):
            return rows.to_dict("records")
        if isinstance(rows, list):
            return [row for row in rows if isinstance(row, dict)]
        return []

    def _member_revenue(self, rows: list[dict[str, Any]]) -> Decimal:
        for row in rows:
            if str(row.get("customer_type", "")).casefold() == "member":
                return self._to_decimal(row.get("revenue"))
        return Decimal("0")

    def _customer_type_text(self, value: Any) -> str:
        labels = {"member": "Hội viên", "guest": "Khách lẻ"}
        return labels.get(str(value or "").casefold(), str(value or ""))

    def _money_text(self, value: Any) -> str:
        return str(int(self._to_decimal(value)))

    def _date_text(self, value: Any) -> str:
        if hasattr(value, "strftime"):
            return value.strftime("%d/%m/%Y")
        return str(value or "")

    def _to_datetime(self, series):
        import pandas as pd

        return pd.to_datetime(series, errors="coerce")

    def _to_decimal(self, value: Any) -> Decimal:
        try:
            return Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0")

    def _payment_text(self, method: Any) -> str:
        labels = {
            "cash": "Tiền mặt",
            "bank_transfer": "Chuyển khoản",
            "card": "Thẻ",
        }
        return labels.get(str(method or ""), str(method or ""))

    def _status_text(self, status: Any) -> str:
        labels = {"paid": "Hoàn tất", "completed": "Hoàn tất"}
        return labels.get(str(status or ""), str(status or ""))

    def _datetime_text(self, value: Any) -> str:
        if hasattr(value, "strftime"):
            return value.strftime("%H:%M - %d/%m/%Y")
        return str(value or "")
