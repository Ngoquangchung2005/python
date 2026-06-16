from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QRectF, QSize, Qt, QUrl
from PyQt6.QtGui import QColor, QDesktopServices, QIcon, QPainter, QPen
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.report_controller import ReportController
from app.views.ui_helpers import add_shadow, apply_app_style, show_error, show_info


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


REPORT_STYLESHEET = """
QWidget#ReportRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#ReportTitle {
    color: #0b1022;
    font-size: 28px;
    font-weight: 950;
}
QLabel#ReportSubtitle {
    color: #373447;
    font-size: 13px;
}
QFrame#ReportPanel, QFrame#MetricCard, QFrame#FilterPanel {
    background: #ffffff;
    border: 1px solid #f0edf8;
    border-radius: 18px;
}
QFrame#ReportMetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#ReportMetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#HighlightMetricItem {
    background: #fbf7ff;
    border: 1px solid #ddceff;
    border-radius: 14px;
}
QFrame#ReportMetricDivider {
    background: #ece8f4;
    border: none;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 19px;
    font-weight: 950;
}
QLineEdit#ReportInput, QComboBox#ReportFilter {
    background: #ffffff;
    border: 1px solid #cfc6eb;
    border-radius: 14px;
    padding: 11px 14px;
    color: #333143;
    font-size: 14px;
}
QLineEdit#ReportInput:focus, QComboBox#ReportFilter:focus {
    border: 1px solid #7d55f0;
}
QComboBox#ReportFilter {
    padding-right: 30px;
}
QComboBox#ReportFilter::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border: none;
    border-top-right-radius: 14px;
    border-bottom-right-radius: 14px;
}
QComboBox#ReportFilter::down-arrow {
    image: none;
    width: 0;
    height: 0;
}
QPushButton#PrimaryButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 12px 20px;
    font-weight: 900;
}
QPushButton#OutlineButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #5c0bdc;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 900;
}
QPushButton#NeutralButton {
    background: #ffffff;
    color: #171329;
    border: 1px solid #d2c9e7;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#SegmentButton {
    background: transparent;
    color: #302d40;
    border: none;
    border-radius: 12px;
    padding: 9px 16px;
    font-weight: 800;
}
QPushButton#SegmentButton:checked {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #d8cdfa;
}
QTableWidget#ReportTable {
    background: #ffffff;
    border: 1px solid #e7e2f0;
    border-radius: 14px;
    gridline-color: #eeeaf4;
    selection-background-color: #efe8ff;
}
QTableWidget#ReportTable::item {
    padding: 8px;
}
QHeaderView::section {
    background: #f2f0fb;
    color: #211d32;
    border: none;
    padding: 12px 10px;
    font-size: 11px;
    font-weight: 850;
}
QFrame#ProgressTrack {
    background: #eee8ff;
    border: none;
    border-radius: 4px;
}
"""


class RevenueProfitChart(QWidget):
    def __init__(self, revenue_values: list[float], profit_values: list[float], parent: QWidget | None = None):
        super().__init__(parent)
        self.revenue_values = revenue_values or [0, 12, 18, 26, 20, 32, 24]
        self.profit_values = profit_values or [0, 4, 7, 12, 8, 14, 10]
        self.setMinimumHeight(420)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        chart = QRectF(58, 36, self.width() - 90, self.height() - 94)
        painter.setPen(QPen(QColor("#eeeaf4"), 1))
        labels = ["0", "10tr", "20tr", "30tr", "40tr"]
        for index, label in enumerate(labels):
            y = chart.bottom() - chart.height() * index / (len(labels) - 1)
            painter.drawLine(int(chart.left()), int(y), int(chart.right()), int(y))
            painter.setPen(QColor("#c3becf"))
            painter.drawText(QRectF(0, y - 9, 48, 18), Qt.AlignmentFlag.AlignRight, label)
            painter.setPen(QPen(QColor("#eeeaf4"), 1))

        days = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
        max_value = max(max(self.revenue_values), max(self.profit_values), 1)
        self._draw_polyline(painter, chart, self.profit_values, max_value, "#b34d00")
        self._draw_polyline(painter, chart, self.revenue_values, max_value, "#5c0bdc")

        painter.setPen(QColor("#4d485e"))
        for index, day in enumerate(days):
            x = chart.left() + chart.width() * index / max(len(days) - 1, 1)
            painter.drawText(QRectF(x - 20, chart.bottom() + 8, 40, 20), Qt.AlignmentFlag.AlignCenter, day)

        legend_y = self.height() - 34
        self._legend_dot(painter, self.width() / 2 - 110, legend_y, "#5c0bdc", "Doanh thu")
        self._legend_dot(painter, self.width() / 2 + 18, legend_y, "#b34d00", "Lợi nhuận")

    def _draw_polyline(self, painter: QPainter, chart: QRectF, values: list[float], max_value: float, color: str) -> None:
        if not values:
            return
        points = []
        for index, value in enumerate(values):
            x = chart.left() + chart.width() * index / max(len(values) - 1, 1)
            y = chart.bottom() - chart.height() * value / max_value
            points.append((x, y))
        painter.setPen(QPen(QColor(color), 3))
        for start, end in zip(points, points[1:]):
            painter.drawLine(int(start[0]), int(start[1]), int(end[0]), int(end[1]))
        painter.setBrush(QColor(color))
        painter.setPen(Qt.PenStyle.NoPen)
        for x, y in points:
            painter.drawEllipse(QRectF(x - 4, y - 4, 8, 8))

    def _legend_dot(self, painter: QPainter, x: float, y: float, color: str, text: str) -> None:
        painter.setBrush(QColor(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(x, y, 10, 10))
        painter.setPen(QColor("#4d485e"))
        painter.drawText(QRectF(x + 16, y - 4, 100, 18), Qt.AlignmentFlag.AlignLeft, text)


class DonutChart(QWidget):
    def __init__(
        self,
        values: list[tuple[str, float, str]],
        center_text: str = "",
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.values = values
        self.center_text = center_text
        self.setMinimumHeight(170)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        size = min(self.width(), self.height()) - 36
        rect = QRectF((self.width() - size) / 2, 16, size, size)
        width = 20
        painter.setPen(QPen(QColor("#e9e4f4"), width))
        painter.drawArc(rect, 0, 360 * 16)
        total = sum(value for _, value, _ in self.values)
        start = 90 * 16
        if total:
            for _, value, color in self.values:
                span = int(-360 * 16 * value / total)
                painter.setPen(QPen(QColor(color), width))
                painter.drawArc(rect, start, span)
                start += span
        if self.center_text:
            painter.setPen(QColor("#0b1022"))
            font = painter.font()
            font.setBold(True)
            font.setPointSize(12)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self.center_text)


class ReportWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = ReportController()
        self.metrics: dict[str, Any] = {}
        self.revenue_rows: list[dict[str, Any]] = []
        self.profit_rows: list[dict[str, Any]] = []
        self.top_products: list[dict[str, Any]] = []
        self.category_rows: list[dict[str, Any]] = []
        self.top_customers: list[dict[str, Any]] = []
        self.member_guest_rows: list[dict[str, Any]] = []
        self.invoice_rows: list[dict[str, Any]] = []
        self.metric_value_labels: dict[str, QLabel] = {}

        self.setWindowTitle("Báo cáo & phân tích")
        self.resize(1180, 860)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + REPORT_STYLESHEET)
        self._build_ui()
        self.refresh_data()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("ReportRoot")
        root.setStyleSheet(REPORT_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)

        layout.addWidget(self._header())
        layout.addWidget(self._filter_panel())
        layout.addWidget(self._metrics_row())

        middle = QHBoxLayout()
        middle.setSpacing(20)
        middle.addWidget(self._revenue_panel(), 2)
        right = QVBoxLayout()
        right.setSpacing(20)
        right.addWidget(self._top_products_panel())
        right.addWidget(self._category_panel())
        middle.addLayout(right, 1)
        layout.addLayout(middle)

        lower = QGridLayout()
        lower.setHorizontalSpacing(20)
        lower.setVerticalSpacing(20)
        lower.addWidget(self._member_guest_panel(), 0, 0)
        lower.addWidget(self._top_customers_panel(), 0, 1, 2, 1)
        lower.addWidget(self._payment_panel(), 1, 0)
        layout.addLayout(lower)
        layout.addWidget(self._sales_log_panel())
        self.setCentralWidget(root)

    def _header(self) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        title = QLabel("Báo cáo & phân tích")
        title.setObjectName("ReportTitle")
        subtitle = QLabel("Theo dõi doanh thu, lợi nhuận, hiệu suất bán hàng, sản phẩm và khách hàng thân thiết.")
        subtitle.setObjectName("ReportSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        return wrapper

    def _filter_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("FilterPanel")
        add_shadow(panel)
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(14)
        self.from_date_input = QLineEdit("05/01/2024")
        self.to_date_input = QLineEdit("05/31/2024")
        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems(["Tổng quan", "Doanh thu", "Sản phẩm", "Khách hàng"])
        self.category_combo = QComboBox()
        self.category_combo.addItem("Tất cả danh mục")
        for widget in [self.from_date_input, self.to_date_input]:
            widget.setObjectName("ReportInput")
            widget.setMinimumHeight(44)
            widget.setFixedWidth(150)
        for widget in [self.report_type_combo, self.category_combo]:
            widget.setObjectName("ReportFilter")
            widget.setMinimumHeight(44)
            widget.setFixedWidth(170)

        for label_text, widget in [
            ("Từ ngày", self.from_date_input),
            ("Đến ngày", self.to_date_input),
            ("Loại báo cáo", self.report_type_combo),
            ("Danh mục", self.category_combo),
        ]:
            field = QVBoxLayout()
            field.setSpacing(6)
            label = QLabel(label_text)
            label.setStyleSheet("font-size: 11px; font-weight: 850; color: #4d485e;")
            field.addWidget(label)
            field.addWidget(widget)
            layout.addLayout(field)

        layout.addStretch()

        reset = QPushButton("Làm mới")
        reset.setObjectName("NeutralButton")
        reset.setMinimumHeight(44)
        reset.clicked.connect(self.reset_filters)
        apply = QPushButton("Áp dụng")
        apply.setObjectName("PrimaryButton")
        apply.setMinimumHeight(44)
        apply.clicked.connect(self.refresh_data)
        export = QPushButton("Xuất báo cáo")
        export.setObjectName("OutlineButton")
        export.setMinimumHeight(44)
        export_menu = QMenu(export)
        csv_action = export_menu.addAction("CSV")
        xlsx_action = export_menu.addAction("Excel (.xlsx)")
        csv_action.triggered.connect(lambda: self.export_summary_report("csv"))
        xlsx_action.triggered.connect(lambda: self.export_summary_report("xlsx"))
        export.setMenu(export_menu)
        layout.addWidget(reset)
        layout.addWidget(apply)
        layout.addWidget(export)
        return panel

    def _metrics_row(self) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("ReportMetricStrip")
        wrapper.setMinimumHeight(148)
        wrapper.setMaximumHeight(164)
        add_shadow(wrapper)
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(0)
        cards = [
            ("revenue", "DOANH THU", "0 VND", "+12.5%", "revenue", "#5c0bdc", "#efe5ff", False),
            ("profit", "LỢI NHUẬN ƯỚC TÍNH", "0 VND", "+8.2%", "reports", "#b34d00", "#ffe7db", False),
            ("orders", "ĐƠN HÀNG", "0", "-1.5%", "invoices", "#087d55", "#d8fae8", False),
            ("avg", "GIÁ TRỊ TB / ĐƠN", "0 VND", "+4.1%", "sales", "#4d5679", "#e3e7ff", False),
            ("top", "BÁN CHẠY NHẤT", "-", "", "product", "#5c0bdc", "#efe5ff", True),
            ("member_rate", "DOANH THU HỘI VIÊN", "0%", "+2.8%", "member", "#b34d00", "#ffe7db", False),
        ]
        for index, (key, title, value, trend, icon, accent, fill, highlight) in enumerate(cards):
            layout.addWidget(self._metric_card(key, title, value, trend, icon, accent, fill, highlight), 1)
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("ReportMetricDivider")
                divider.setFixedWidth(1)
                divider.setFixedHeight(58)
                layout.addWidget(divider, 0, Qt.AlignmentFlag.AlignVCenter)
        return wrapper

    def _metric_card(
        self,
        key: str,
        title: str,
        value: str,
        trend: str,
        icon_name: str,
        accent: str,
        fill: str,
        highlight: bool,
    ) -> QFrame:
        card = QFrame()
        card.setObjectName("HighlightMetricItem" if highlight else "ReportMetricItem")
        card.setMinimumHeight(122)
        layout = QHBoxLayout(card)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(11)

        icon = QLabel()
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFixedSize(34, 34)
        icon.setStyleSheet(f"background: {fill}; color: {accent}; border-radius: 17px; font-weight: 950;")
        metric_icon = self._make_icon(icon_name, accent, 17)
        if metric_icon.isNull():
            icon.setText(title[:1])
        else:
            icon.setPixmap(metric_icon.pixmap(QSize(17, 17)))
        layout.addWidget(icon, 0, Qt.AlignmentFlag.AlignVCenter)

        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(7)
        title_label = QLabel(title)
        title_label.setWordWrap(True)
        title_label.setStyleSheet("font-size: 10px; font-weight: 850; color: #5f596f;")
        value_label = QLabel(value)
        value_label.setWordWrap(True)
        value_label.setMinimumHeight(46)
        value_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        value_label.setStyleSheet("font-size: 18px; font-weight: 950; color: #0b1022;")
        text_box.addWidget(title_label)
        text_box.addWidget(value_label)
        if trend:
            trend_label = QLabel(trend)
            trend_label.setStyleSheet(
                "background: #dcf6eb; color: #087d55; border-radius: 11px; padding: 4px 8px; font-size: 11px;"
                if not trend.startswith("-")
                else "background: #ffe8e8; color: #c81919; border-radius: 11px; padding: 4px 8px; font-size: 11px;"
            )
            text_box.addWidget(trend_label, 0, Qt.AlignmentFlag.AlignLeft)
        else:
            text_box.addStretch()
        layout.addLayout(text_box, 1)
        self.metric_value_labels[key] = value_label
        return card

    def _make_icon(self, name: str, color: str, size: int) -> QIcon:
        path = ICON_DIR / f"{name}.svg"
        if not path.exists():
            return QIcon()
        pixmap = QIcon(str(path)).pixmap(QSize(size, size))
        if pixmap.isNull():
            return QIcon()
        painter = QPainter(pixmap)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(pixmap.rect(), QColor(color))
        painter.end()
        return QIcon(pixmap)

    def _revenue_panel(self) -> QFrame:
        self.revenue_panel = QFrame()
        self.revenue_panel.setObjectName("ReportPanel")
        add_shadow(self.revenue_panel)
        self.revenue_layout = QVBoxLayout(self.revenue_panel)
        self.revenue_layout.setContentsMargins(24, 22, 24, 22)
        self.revenue_layout.setSpacing(14)
        self._refresh_revenue_panel()
        return self.revenue_panel

    def _top_products_panel(self) -> QFrame:
        self.top_products_panel = QFrame()
        self.top_products_panel.setObjectName("ReportPanel")
        add_shadow(self.top_products_panel)
        self.top_products_layout = QVBoxLayout(self.top_products_panel)
        self.top_products_layout.setContentsMargins(24, 22, 24, 22)
        self.top_products_layout.setSpacing(14)
        self._refresh_top_products()
        return self.top_products_panel

    def _category_panel(self) -> QFrame:
        self.category_panel = QFrame()
        self.category_panel.setObjectName("ReportPanel")
        add_shadow(self.category_panel)
        self.category_layout = QVBoxLayout(self.category_panel)
        self.category_layout.setContentsMargins(24, 22, 24, 22)
        self.category_layout.setSpacing(14)
        self._refresh_category_panel()
        return self.category_panel

    def _member_guest_panel(self) -> QFrame:
        self.member_panel = QFrame()
        self.member_panel.setObjectName("ReportPanel")
        add_shadow(self.member_panel)
        self.member_layout = QHBoxLayout(self.member_panel)
        self.member_layout.setContentsMargins(24, 22, 24, 22)
        self.member_layout.setSpacing(18)
        self._refresh_member_guest()
        return self.member_panel

    def _payment_panel(self) -> QFrame:
        self.payment_panel = QFrame()
        self.payment_panel.setObjectName("ReportPanel")
        add_shadow(self.payment_panel)
        self.payment_layout = QVBoxLayout(self.payment_panel)
        self.payment_layout.setContentsMargins(24, 22, 24, 22)
        self.payment_layout.setSpacing(12)
        self._refresh_payment_panel()
        return self.payment_panel

    def _top_customers_panel(self) -> QFrame:
        self.customers_panel = QFrame()
        self.customers_panel.setObjectName("ReportPanel")
        add_shadow(self.customers_panel)
        self.customers_layout = QVBoxLayout(self.customers_panel)
        self.customers_layout.setContentsMargins(24, 22, 24, 22)
        self.customers_layout.setSpacing(12)
        self._refresh_top_customers()
        return self.customers_panel

    def _sales_log_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("ReportPanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 16)
        layout.setSpacing(0)
        header = QHBoxLayout()
        header.setContentsMargins(24, 22, 24, 22)
        title = QLabel("Nhật ký bán hàng chi tiết")
        title.setObjectName("PanelTitle")
        header.addWidget(title)
        header.addStretch()
        filter_button = QPushButton("Lọc")
        filter_button.setObjectName("SegmentButton")
        header.addWidget(filter_button)
        layout.addLayout(header)
        self.sales_table = QTableWidget()
        self.sales_table.setObjectName("ReportTable")
        self.sales_table.setColumnCount(6)
        self.sales_table.setHorizontalHeaderLabels(["NGÀY", "ĐƠN HÀNG", "DOANH THU", "LỢI NHUẬN ƯỚC TÍNH", "BÁN CHẠY", "THAO TÁC"])
        self.sales_table.verticalHeader().setVisible(False)
        self.sales_table.setShowGrid(True)
        self.sales_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.sales_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sales_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.sales_table)
        return panel

    def refresh_data(self) -> None:
        self.metrics = self._response_data(self.controller.get_dashboard_metrics(), {})
        self.revenue_rows = self._records(self.controller.get_revenue_by_day())
        self.profit_rows = self._records(self.controller.get_profit_report())
        self.top_products = self._records(self.controller.get_top_selling_products())
        self.category_rows = self._records(self.controller.get_product_count_by_category())
        self.top_customers = self._records(self.controller.get_top_customers())
        self.member_guest_rows = self._records(self.controller.get_member_vs_guest_revenue())
        self.invoice_rows = self._records(self.controller.get_recent_invoices(30))
        self._refresh_all()

    def reset_filters(self) -> None:
        self.from_date_input.setText("05/01/2024")
        self.to_date_input.setText("05/31/2024")
        self.report_type_combo.setCurrentIndex(0)
        self.category_combo.setCurrentIndex(0)
        self.refresh_data()

    def export_summary_report(self, file_format: str) -> None:
        payload = self._report_export_payload()
        if file_format == "xlsx":
            response = self.controller.export_summary_report_xlsx(payload)
        else:
            response = self.controller.export_summary_report_csv(payload)

        if not response.success:
            show_error(self, response.message)
            return

        report_path = str(response.data or "").strip()
        if not report_path:
            show_error(self, "Không tạo được file báo cáo")
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(report_path))
        show_info(self, f"Đã xuất báo cáo tổng hợp:\n{report_path}")

    def _report_export_payload(self) -> dict[str, Any]:
        return {
            "filters": {
                "from_date": self.from_date_input.text().strip(),
                "to_date": self.to_date_input.text().strip(),
                "report_type": self.report_type_combo.currentText(),
                "category": self.category_combo.currentText(),
            },
            "metrics": self.metrics,
            "revenue_rows": self.revenue_rows,
            "profit_rows": self.profit_rows,
            "top_products": self.top_products,
            "category_rows": self.category_rows,
            "top_customers": self.top_customers,
            "member_guest_rows": self.member_guest_rows,
            "invoice_rows": self.invoice_rows,
        }

    def _refresh_all(self) -> None:
        self._refresh_metrics()
        self._refresh_revenue_panel()
        self._refresh_top_products()
        self._refresh_category_panel()
        self._refresh_member_guest()
        self._refresh_payment_panel()
        self._refresh_top_customers()
        self._refresh_sales_log()

    def _refresh_metrics(self) -> None:
        total_revenue = self._to_decimal(self.metrics.get("total_revenue", 0))
        order_count = int(self.metrics.get("invoice_count", 0) or 0)
        profit = sum((self._to_decimal(row.get("estimated_profit", 0)) for row in self.profit_rows), Decimal("0"))
        avg = total_revenue / order_count if order_count else Decimal("0")
        top_name = self.top_products[0].get("product_name", "-") if self.top_products else "-"
        member_revenue = self._member_revenue()
        member_rate = (member_revenue / total_revenue * 100) if total_revenue else Decimal("0")
        self.metric_value_labels["revenue"].setText(f"{self._money(total_revenue)} VND")
        self.metric_value_labels["profit"].setText(f"{self._money(profit)} VND")
        self.metric_value_labels["orders"].setText(self._format_count(order_count))
        self.metric_value_labels["avg"].setText(f"{self._money(avg)} VND")
        self.metric_value_labels["top"].setText(str(top_name)[:18] + ("..." if len(str(top_name)) > 18 else ""))
        self.metric_value_labels["member_rate"].setText(f"{float(member_rate):.1f}%")

    def _refresh_revenue_panel(self) -> None:
        if not hasattr(self, "revenue_layout"):
            return
        self._clear_layout(self.revenue_layout)
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("Tổng quan doanh thu & lợi nhuận")
        title.setObjectName("PanelTitle")
        subtitle = QLabel("Xu hướng theo khoảng thời gian đang chọn")
        subtitle.setStyleSheet("color: #4d485e;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box, 1)
        tabs = QHBoxLayout()
        for index, text in enumerate(["Ngày", "Tuần", "Tháng"]):
            button = QPushButton(text)
            button.setObjectName("SegmentButton")
            button.setCheckable(True)
            button.setChecked(index == 0)
            tabs.addWidget(button)
        header.addLayout(tabs)
        self.revenue_layout.addLayout(header)
        revenue_values = [self._to_float(row.get("revenue", 0)) / 1_000_000 for row in self.revenue_rows[-7:]]
        profit_values = [self._to_float(row.get("estimated_profit", 0)) / 1_000_000 for row in self.profit_rows[-7:]]
        self.revenue_layout.addWidget(RevenueProfitChart(revenue_values, profit_values), 1)

    def _refresh_top_products(self) -> None:
        if not hasattr(self, "top_products_layout"):
            return
        self._clear_layout(self.top_products_layout)
        title = QLabel("Sản phẩm bán chạy")
        title.setObjectName("PanelTitle")
        self.top_products_layout.addWidget(title)
        max_qty = max([int(row.get("total_quantity", 0) or 0) for row in self.top_products] or [1])
        if not self.top_products:
            self.top_products_layout.addWidget(self._empty_label("Chưa có dữ liệu sản phẩm bán chạy."))
        else:
            for row in self.top_products[:5]:
                self.top_products_layout.addWidget(
                    self._progress_row(str(row.get("product_name", "")), int(row.get("total_quantity", 0) or 0), max_qty, "sp", "#5c0bdc")
                )
        self.top_products_layout.addStretch()

    def _refresh_category_panel(self) -> None:
        if not hasattr(self, "category_layout"):
            return
        self._clear_layout(self.category_layout)
        title = QLabel("Sản phẩm theo danh mục")
        title.setObjectName("PanelTitle")
        self.category_layout.addWidget(title)
        colors = ["#7c28ef", "#c5a8ff", "#b44a00", "#c8bdd4"]
        values = [
            (str(row.get("category_name", "Khác")), float(row.get("product_count", 0) or 0), colors[index % len(colors)])
            for index, row in enumerate(self.category_rows[:4])
        ]
        total = sum(value for _, value, _ in values)
        self.category_layout.addWidget(DonutChart(values, f"Tổng\n{self._format_count(total)}"))
        legend_grid = QGridLayout()
        legend_grid.setHorizontalSpacing(18)
        legend_grid.setVerticalSpacing(8)
        for index, (name, value, color) in enumerate(values):
            percent = int(value / total * 100) if total else 0
            legend_grid.addWidget(self._legend_row(f"{name} ({percent}%)", color), index // 2, index % 2)
        self.category_layout.addLayout(legend_grid)

    def _refresh_member_guest(self) -> None:
        if not hasattr(self, "member_layout"):
            return
        self._clear_layout(self.member_layout)
        text_box = QVBoxLayout()
        title = QLabel("Doanh thu hội viên / khách lẻ")
        title.setObjectName("PanelTitle")
        member_revenue = self._member_revenue()
        total_revenue = sum((self._to_decimal(row.get("revenue", 0)) for row in self.member_guest_rows), Decimal("0"))
        percent = (member_revenue / total_revenue * 100) if total_revenue else Decimal("0")
        desc = QLabel(
            f"Hội viên đang đóng góp {float(percent):.1f}% tổng doanh thu trong dữ liệu hiện tại."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #4d485e;")
        text_box.addWidget(title)
        text_box.addWidget(desc)
        values = [("Hội viên", float(member_revenue), "#5c0bdc"), ("Khách lẻ", float(total_revenue - member_revenue), "#d8c9ff")]
        self.member_layout.addLayout(text_box, 2)
        self.member_layout.addWidget(DonutChart(values, f"{float(percent):.1f}%"), 1)

    def _refresh_payment_panel(self) -> None:
        if not hasattr(self, "payment_layout"):
            return
        self._clear_layout(self.payment_layout)
        title = QLabel("Phương thức thanh toán")
        title.setObjectName("PanelTitle")
        self.payment_layout.addWidget(title)
        counts = {
            "Tiền mặt": sum(1 for row in self.invoice_rows if row.get("payment_method") == "cash"),
            "Chuyển khoản": sum(1 for row in self.invoice_rows if row.get("payment_method") == "bank_transfer"),
            "Thẻ": sum(1 for row in self.invoice_rows if row.get("payment_method") == "card"),
        }
        total = sum(counts.values()) or 1
        colors = {"Tiền mặt": "#5c0bdc", "Chuyển khoản": "#b44a00", "Thẻ": "#007b55"}
        for label, count in counts.items():
            percent = int(round(count / total * 100))
            self.payment_layout.addWidget(self._progress_row(label, percent, 100, "%", colors[label]))

    def _refresh_top_customers(self) -> None:
        if not hasattr(self, "customers_layout"):
            return
        self._clear_layout(self.customers_layout)
        header = QHBoxLayout()
        title = QLabel("Khách hàng chi tiêu cao")
        title.setObjectName("PanelTitle")
        view_all = QPushButton("Xem tất cả")
        view_all.setObjectName("SegmentButton")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(view_all)
        self.customers_layout.addLayout(header)
        table = QTableWidget()
        table.setObjectName("ReportTable")
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["HẠNG", "KHÁCH HÀNG", "TỔNG CHI", "CẤP"])
        table.verticalHeader().setVisible(False)
        table.setShowGrid(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        table.setRowCount(len(self.top_customers[:5]))
        for index, row in enumerate(self.top_customers[:5]):
            values = [
                f"#{index + 1}",
                str(row.get("full_name", "")),
                f"{self._money(row.get('total_spent', 0))} VND",
                str(row.get("rank_level", "")).upper(),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                table.setItem(index, column, item)
            table.setRowHeight(index, 42)
        self.customers_layout.addWidget(table, 1)

    def _refresh_sales_log(self) -> None:
        rows = self.revenue_rows[-5:]
        self.sales_table.setRowCount(len(rows))
        best = self.top_products[0].get("product_name", "-") if self.top_products else "-"
        profit_by_date = {str(row.get("date")): row.get("estimated_profit", 0) for row in self.profit_rows}
        for index, row in enumerate(rows):
            key = str(row.get("date"))
            values = [
                self._date_label(row.get("date"), index),
                str(int(row.get("invoice_count", 0) or 0)),
                f"{self._money(row.get('revenue', 0))} VND",
                f"{self._money(profit_by_date.get(key, 0))} VND",
                str(best),
                "Xem",
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if column == 2:
                    item.setForeground(QColor("#5c0bdc"))
                if column == 3:
                    item.setForeground(QColor("#007b55"))
                self.sales_table.setItem(index, column, item)
            self.sales_table.setRowHeight(index, 42)
        self.sales_table.resizeColumnsToContents()
        self.sales_table.horizontalHeader().setStretchLastSection(True)

    def _progress_row(self, label: str, value: int, max_value: int, suffix: str, color: str) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        top = QHBoxLayout()
        name = QLabel(label)
        name.setStyleSheet("color: #302d40;")
        amount = QLabel(f"{value} {suffix}".strip())
        amount.setStyleSheet("color: #302d40;")
        top.addWidget(name)
        top.addStretch()
        top.addWidget(amount)
        track = QFrame()
        track.setObjectName("ProgressTrack")
        track.setFixedHeight(7)
        fill = QFrame(track)
        fill.setStyleSheet(f"background: {color}; border-radius: 4px;")
        ratio = min(max(value / max(max_value, 1), 0), 1)
        fill.setGeometry(0, 0, max(4, int(210 * ratio)), 7)
        layout.addLayout(top)
        layout.addWidget(track)
        return wrapper

    def _empty_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        label.setMinimumHeight(120)
        label.setStyleSheet(
            "background: #fbfaff; color: #6d6878; border: 1px dashed #d9d2ea; "
            "border-radius: 14px; padding: 18px; font-size: 13px;"
        )
        return label

    def _legend_row(self, text: str, color: str) -> QWidget:
        row = QWidget()
        row.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(7)
        dot = QLabel()
        dot.setFixedSize(9, 9)
        dot.setStyleSheet(f"background: {color}; border-radius: 4px;")
        label = QLabel(text)
        label.setStyleSheet("background: transparent; font-size: 11px; color: #4d485e;")
        layout.addWidget(dot)
        layout.addWidget(label)
        layout.addStretch()
        return row

    def _response_data(self, response, fallback):
        if not response.success:
            show_error(self, response.message)
            return fallback
        return response.data if response.data is not None else fallback

    def _records(self, response) -> list[dict[str, Any]]:
        data = self._response_data(response, None)
        if data is None or getattr(data, "empty", True):
            return []
        return data.to_dict("records")

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child = item.layout()
            if widget:
                widget.deleteLater()
            elif child:
                self._clear_layout(child)

    def _member_revenue(self) -> Decimal:
        for row in self.member_guest_rows:
            if str(row.get("customer_type", "")).casefold() == "member":
                return self._to_decimal(row.get("revenue", 0))
        return Decimal("0")

    def _date_label(self, value: Any, index: int) -> str:
        if isinstance(value, date):
            if index == len(self.revenue_rows[-5:]) - 1:
                return f"Hôm nay, {value.strftime('%d/%m')}"
            return value.strftime("%d/%m/%Y")
        return str(value or "-")

    def _format_count(self, value: Any) -> str:
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return "0"

    def _money(self, value: Any) -> str:
        amount = self._to_decimal(value)
        return f"{int(amount):,}"

    def _to_decimal(self, value: Any) -> Decimal:
        try:
            return Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0")

    def _to_float(self, value: Any) -> float:
        try:
            return float(value or 0)
        except (TypeError, ValueError):
            return 0.0
