from __future__ import annotations

from app.controllers.base_controller import BaseController, ControllerResponse
from app.services.report_service import ReportService


class ReportController(BaseController):
    def __init__(self, report_service: ReportService | None = None):
        self.report_service = report_service or ReportService()

    def get_dashboard_metrics(self) -> ControllerResponse:
        return self._handle(self.report_service.get_dashboard_metrics)

    def get_revenue_by_day(self) -> ControllerResponse:
        return self._handle(self.report_service.get_revenue_by_day)

    def get_top_selling_products(self) -> ControllerResponse:
        return self._handle(self.report_service.get_top_selling_products)

    def get_product_count_by_category(self) -> ControllerResponse:
        return self._handle(self.report_service.get_product_count_by_category)

    def get_profit_report(self) -> ControllerResponse:
        return self._handle(self.report_service.get_profit_report)

    def get_customer_rank_report(self) -> ControllerResponse:
        return self._handle(self.report_service.get_customer_rank_report)

    def get_top_customers(self) -> ControllerResponse:
        return self._handle(self.report_service.get_top_customers)

    def get_member_vs_guest_revenue(self) -> ControllerResponse:
        return self._handle(self.report_service.get_member_vs_guest_revenue)

    def get_recent_invoices(self, limit: int = 8) -> ControllerResponse:
        return self._handle(lambda: self.report_service.get_recent_invoices(limit))

    def get_invoice_details(self, invoice_id: int) -> ControllerResponse:
        return self._handle(lambda: self.report_service.get_invoice_details(invoice_id))

    def export_invoices_csv(self, invoices: list[dict]) -> ControllerResponse:
        return self._handle(
            lambda: self.report_service.export_invoices_csv(invoices),
            "Đã xuất danh sách hóa đơn",
        )

    def export_summary_report_csv(self, report_data: dict) -> ControllerResponse:
        return self._handle(
            lambda: self.report_service.export_summary_report_csv(report_data),
            "Đã xuất báo cáo tổng hợp CSV",
        )

    def export_summary_report_xlsx(self, report_data: dict) -> ControllerResponse:
        return self._handle(
            lambda: self.report_service.export_summary_report_xlsx(report_data),
            "Đã xuất báo cáo tổng hợp Excel",
        )

    def export_invoice_pdf(self, invoice_id: int) -> ControllerResponse:
        return self._handle(
            lambda: self.report_service.export_invoice_pdf(invoice_id),
            "Đã tạo file PDF hóa đơn",
        )

    def show_revenue_chart(self) -> ControllerResponse:
        return self._handle(
            lambda: self.report_service.plot_dataframe(
                self.report_service.get_revenue_by_day(),
                "date",
                "revenue",
                "Revenue by day",
                "line",
            )
        )

    def show_top_products_chart(self) -> ControllerResponse:
        return self._handle(
            lambda: self.report_service.plot_dataframe(
                self.report_service.get_top_selling_products(),
                "product_name",
                "total_quantity",
                "Top selling products",
                "bar",
            )
        )

    def show_customer_rank_chart(self) -> ControllerResponse:
        return self._handle(
            lambda: self.report_service.plot_dataframe(
                self.report_service.get_customer_rank_report(),
                "rank_level",
                "customer_count",
                "Customer rank report",
                "bar",
            )
        )
