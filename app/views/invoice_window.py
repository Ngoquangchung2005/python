from __future__ import annotations

from datetime import date, datetime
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
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.report_controller import ReportController
from app.views.ui_helpers import add_shadow, apply_app_style, show_error, show_info


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


INVOICE_STYLESHEET = """
QWidget#InvoiceRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#InvoiceTitle {
    color: #0b1022;
    font-size: 34px;
    font-weight: 950;
}
QLabel#InvoiceSubtitle {
    color: #373447;
    font-size: 14px;
}
QFrame#InvoicePanel, QFrame#InvoiceSideCard {
    background: #ffffff;
    border: 1px solid #f0edf8;
    border-radius: 18px;
}
QFrame#InvoiceMetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#InvoiceMetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#InvoiceMetricDivider {
    background: #ece8f4;
    border: none;
}
QFrame#InvoiceFilterPanel {
    background: #fbfaff;
    border: 1px solid #ede8f6;
    border-radius: 16px;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 20px;
    font-weight: 900;
}
QLineEdit#InvoiceInput, QComboBox#InvoiceFilter {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 14px;
    padding: 11px 14px;
    color: #333143;
    font-size: 14px;
}
QLineEdit#InvoiceInput:focus, QComboBox#InvoiceFilter:focus {
    border: 1px solid #7d55f0;
}
QComboBox#InvoiceFilter {
    padding-right: 30px;
}
QComboBox#InvoiceFilter::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border: none;
    border-top-right-radius: 14px;
    border-bottom-right-radius: 14px;
}
QComboBox#InvoiceFilter::down-arrow {
    image: none;
    width: 0;
    height: 0;
}
QPushButton#InvoicePrimaryButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 12px 20px;
    font-size: 15px;
    font-weight: 900;
}
QPushButton#InvoicePrimaryButton:hover {
    background: #4f0abd;
}
QPushButton#InvoiceOutlineButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #d2c9e7;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#InvoiceNeutralButton {
    background: #eef0ff;
    color: #171329;
    border: none;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#ActionButton {
    background: transparent;
    color: #302d40;
    border: none;
    border-radius: 6px;
    padding: 6px;
    font-weight: 900;
}
QPushButton#ActionButton:hover {
    background: #eee8ff;
    color: #5c0bdc;
}
QTableWidget#InvoiceTable {
    background: #ffffff;
    border: 1px solid #e7e2f0;
    border-radius: 14px;
    gridline-color: #ece8f5;
    selection-background-color: #efe8ff;
    alternate-background-color: #fbfaff;
    color: #101326;
}
QTableWidget#InvoiceTable::item {
    padding: 10px 12px;
    border-bottom: 1px solid #f0edf6;
}
QHeaderView::section {
    background: #f4f1ff;
    color: #211d32;
    border: none;
    border-bottom: 1px solid #d8d1e7;
    padding: 13px 10px;
    font-size: 12px;
    font-weight: 850;
}
"""


class RevenueBarChart(QWidget):
    def __init__(self, values: list[float], parent: QWidget | None = None):
        super().__init__(parent)
        self.values = values or [12, 25, 41, 30]
        self.setMinimumHeight(170)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        area = QRectF(16, 24, self.width() - 32, self.height() - 54)
        max_value = max(max(self.values), 1)
        bar_width = min(32, area.width() / max(len(self.values), 1) * 0.55)
        labels = ["08:00", "09:00", "10:00", "11:00"][: len(self.values)]
        for index, value in enumerate(self.values):
            slot = area.width() / len(self.values)
            height = area.height() * value / max_value
            x = area.left() + index * slot + (slot - bar_width) / 2
            y = area.bottom() - height
            color = "#5c0bdc" if index == 2 else "#ded2ff"
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(color))
            painter.drawRoundedRect(QRectF(x, y, bar_width, height), 3, 3)
            painter.setPen(QColor("#2f2b40"))
            painter.drawText(QRectF(x - 10, area.bottom() + 8, bar_width + 20, 20), Qt.AlignmentFlag.AlignCenter, labels[index])


class PaymentDonutChart(QWidget):
    def __init__(self, values: list[tuple[str, float, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.values = values
        self.setMinimumHeight(150)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        size = min(self.width(), self.height()) - 28
        rect = QRectF(16, 16, size, size)
        width = 15
        painter.setPen(QPen(QColor("#dfe5ff"), width))
        painter.drawArc(rect, 0, 360 * 16)

        total = sum(value for _, value, _ in self.values)
        start = 90 * 16
        if total > 0:
            for _, value, color in self.values:
                span = int(-360 * 16 * value / total)
                painter.setPen(QPen(QColor(color), width))
                painter.drawArc(rect, start, span)
                start += span


class InvoiceWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.report_controller = ReportController()
        self.invoices: list[dict[str, Any]] = []
        self.filtered_invoices: list[dict[str, Any]] = []
        self.selected_invoice: dict[str, Any] | None = None
        self.metric_value_labels: dict[str, QLabel] = {}

        self.setWindowTitle("Quản lý hóa đơn")
        self.resize(1180, 760)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + INVOICE_STYLESHEET)
        self._build_ui()
        self.refresh_data()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("InvoiceRoot")
        root.setStyleSheet(INVOICE_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(22)

        layout.addWidget(self._header())
        body = QHBoxLayout()
        body.setSpacing(22)

        left = QVBoxLayout()
        left.setSpacing(22)
        left.addWidget(self._metrics_row())
        left.addWidget(self._filter_panel())
        left.addWidget(self._invoice_table_panel(), 1)
        body.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(22)
        right.addWidget(self._revenue_trend_panel())
        right.addWidget(self._payment_method_panel())
        right.addWidget(self._details_panel(), 1)
        body.addLayout(right, 1)

        layout.addLayout(body, 1)
        self.setCentralWidget(root)

    def _header(self) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        title = QLabel("Quản lý hóa đơn")
        title.setObjectName("InvoiceTitle")
        subtitle = QLabel("Tra cứu hóa đơn bán hàng, thanh toán, khách hàng và in hóa đơn PDF.")
        subtitle.setObjectName("InvoiceSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        return wrapper

    def _metrics_row(self) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("InvoiceMetricStrip")
        wrapper.setMinimumHeight(112)
        wrapper.setMaximumHeight(122)
        add_shadow(wrapper)
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(0)
        cards = [
            ("count", "TỔNG HÓA ĐƠN", "0", "invoices", "#5c0bdc", "#efe5ff"),
            ("today", "HÓA ĐƠN HÔM NAY", "0", "plus", "#087d55", "#d8fae8"),
            ("revenue", "TỔNG DOANH THU", "0", "revenue", "#5c0bdc", "#dfe5ff"),
            ("member", "DOANH THU HỘI VIÊN", "0", "member", "#9a3b10", "#ffe5d5"),
            ("guest", "DOANH THU KHÁCH LẺ", "0", "sales", "#555b85", "#e7e9ff"),
        ]
        for index, (key, title, value, icon, accent, fill) in enumerate(cards):
            layout.addWidget(self._metric_item(key, title, value, icon, accent, fill), 1)
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("InvoiceMetricDivider")
                divider.setFixedWidth(1)
                divider.setFixedHeight(58)
                layout.addWidget(divider, 0, Qt.AlignmentFlag.AlignVCenter)
        return wrapper

    def _metric_item(self, key: str, title: str, value: str, icon: str, accent: str, fill: str) -> QFrame:
        item = QFrame()
        item.setObjectName("InvoiceMetricItem")
        item.setMinimumHeight(90)
        layout = QHBoxLayout(item)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(11)
        icon_label = QLabel()
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFixedSize(34, 34)
        icon_label.setStyleSheet(
            f"background: {fill}; color: {accent}; border-radius: 17px; font-weight: 950;"
        )
        metric_icon = self._make_icon(icon, accent, 17)
        if metric_icon.isNull():
            icon_label.setText(icon.strip()[:2].upper())
        else:
            icon_label.setPixmap(metric_icon.pixmap(QSize(17, 17)))
        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(5)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 10px; font-weight: 850; color: #5f596f;")
        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 22px; font-weight: 950; color: #0b1022;")
        text_box.addWidget(title_label)
        text_box.addWidget(value_label)
        layout.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(text_box, 1)
        self.metric_value_labels[key] = value_label
        return item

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

    def _filter_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("InvoiceFilterPanel")
        add_shadow(panel)
        layout = QGridLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setHorizontalSpacing(16)
        layout.setVerticalSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("InvoiceInput")
        self.search_input.setPlaceholderText("Mã hóa đơn, khách hàng, nhân viên...")
        search_icon = ICON_DIR / "search.svg"
        if search_icon.exists():
            self.search_input.addAction(QIcon(str(search_icon)), QLineEdit.ActionPosition.LeadingPosition)
        self.from_input = QLineEdit()
        self.from_input.setObjectName("InvoiceInput")
        self.from_input.setPlaceholderText("Từ ngày")
        self.to_input = QLineEdit()
        self.to_input.setObjectName("InvoiceInput")
        self.to_input.setPlaceholderText("Đến ngày")
        self.payment_filter = QComboBox()
        self.payment_filter.setObjectName("InvoiceFilter")
        self.payment_filter.addItem("Tất cả", None)
        self.payment_filter.addItem("Tiền mặt", "cash")
        self.payment_filter.addItem("Chuyển khoản", "bank_transfer")
        self.payment_filter.addItem("Thẻ", "card")

        for widget in [self.search_input, self.from_input, self.to_input]:
            widget.setMinimumHeight(44)
            widget.textChanged.connect(self.apply_filters)
        self.payment_filter.setMinimumHeight(44)
        self.payment_filter.currentIndexChanged.connect(self.apply_filters)

        labels = ["Tìm kiếm", "Từ ngày", "Đến ngày", "Thanh toán"]
        widgets = [self.search_input, self.from_input, self.to_input, self.payment_filter]
        for column, (label_text, widget) in enumerate(zip(labels, widgets)):
            label = QLabel(label_text)
            label.setStyleSheet("font-weight: 850; color: #2f2b40;")
            layout.addWidget(label, 0, column)
            layout.addWidget(widget, 1, column)

        reset = QPushButton("Đặt lại")
        reset.setObjectName("InvoiceNeutralButton")
        reset.setMinimumHeight(44)
        reset.clicked.connect(self.reset_filters)
        search = QPushButton("Tìm kiếm")
        search.setObjectName("InvoicePrimaryButton")
        search.setMinimumHeight(44)
        search.clicked.connect(self.apply_filters)
        export = QPushButton("Xuất")
        export.setObjectName("InvoiceOutlineButton")
        export.setMinimumHeight(44)
        export.clicked.connect(self.export_invoices_csv)
        layout.addWidget(reset, 2, 2)
        layout.addWidget(search, 2, 3)
        layout.addWidget(export, 2, 4)
        layout.setColumnStretch(4, 0)
        return panel

    def _invoice_table_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("InvoicePanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 18)
        layout.setSpacing(0)

        title = QLabel("Danh sách hóa đơn")
        title.setObjectName("PanelTitle")
        title.setContentsMargins(24, 22, 24, 18)
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setObjectName("InvoiceTable")
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["MÃ HÓA ĐƠN", "KHÁCH HÀNG", "TỔNG TIỀN", "THANH TOÁN", "THỜI GIAN", "TRẠNG THÁI", "THAO TÁC"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.cellClicked.connect(self.select_row)
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for column, width in {0: 130, 2: 130, 3: 130, 4: 150, 5: 130, 6: 130}.items():
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setMinimumHeight(420)
        layout.addWidget(self.table, 1)
        return panel

    def _revenue_trend_panel(self) -> QFrame:
        self.trend_panel = QFrame()
        self.trend_panel.setObjectName("InvoiceSideCard")
        add_shadow(self.trend_panel)
        self.trend_layout = QVBoxLayout(self.trend_panel)
        self.trend_layout.setContentsMargins(24, 22, 24, 22)
        self.trend_layout.setSpacing(12)
        self._refresh_revenue_trend()
        return self.trend_panel

    def _payment_method_panel(self) -> QFrame:
        self.payment_panel = QFrame()
        self.payment_panel.setObjectName("InvoiceSideCard")
        add_shadow(self.payment_panel)
        self.payment_layout = QVBoxLayout(self.payment_panel)
        self.payment_layout.setContentsMargins(24, 22, 24, 22)
        self.payment_layout.setSpacing(12)
        self._refresh_payment_methods()
        return self.payment_panel

    def _details_panel(self) -> QFrame:
        self.details_panel = QFrame()
        self.details_panel.setObjectName("InvoiceSideCard")
        add_shadow(self.details_panel)
        self.details_layout = QVBoxLayout(self.details_panel)
        self.details_layout.setContentsMargins(24, 22, 24, 22)
        self.details_layout.setSpacing(14)
        self._refresh_details()
        return self.details_panel

    def refresh_data(self) -> None:
        response = self.report_controller.get_recent_invoices(500)
        if not response.success:
            show_error(self, response.message)
            self.invoices = []
        else:
            df = response.data
            self.invoices = [] if df is None or getattr(df, "empty", True) else df.to_dict("records")
        self.apply_filters()
        self._refresh_metrics()
        self._refresh_revenue_trend()
        self._refresh_payment_methods()

    def apply_filters(self) -> None:
        keyword = self.search_input.text().strip().casefold() if hasattr(self, "search_input") else ""
        payment = self.payment_filter.currentData() if hasattr(self, "payment_filter") else None
        from_date = self._parse_date(self.from_input.text()) if hasattr(self, "from_input") else None
        to_date = self._parse_date(self.to_input.text()) if hasattr(self, "to_input") else None
        rows = []
        for invoice in self.invoices:
            haystack = " ".join(
                [
                    str(invoice.get("invoice_code", "")),
                    str(invoice.get("customer_name", "")),
                    str(invoice.get("customer_phone", "")),
                    str(invoice.get("staff_name", "")),
                ]
            ).casefold()
            if keyword and keyword not in haystack:
                continue
            if payment is not None and invoice.get("payment_method") != payment:
                continue
            created = self._as_date(invoice.get("created_at"))
            if from_date and created and created < from_date:
                continue
            if to_date and created and created > to_date:
                continue
            rows.append(invoice)
        self.filtered_invoices = rows
        if rows and self.selected_invoice not in rows:
            self.selected_invoice = rows[0]
        elif not rows:
            self.selected_invoice = None
        self._fill_table()
        self._refresh_details()

    def reset_filters(self) -> None:
        self.search_input.clear()
        self.from_input.clear()
        self.to_input.clear()
        self.payment_filter.setCurrentIndex(0)
        self.apply_filters()

    def select_row(self, row: int, _column: int) -> None:
        if row < 0 or row >= len(self.filtered_invoices):
            return
        self.selected_invoice = self.filtered_invoices[row]
        self._refresh_details()

    def export_invoices_csv(self) -> None:
        if not self.filtered_invoices:
            show_error(self, "Không có hóa đơn để xuất")
            return

        response = self.report_controller.export_invoices_csv(self.filtered_invoices)
        if not response.success:
            show_error(self, response.message)
            return

        csv_path = str(response.data or "").strip()
        if not csv_path:
            show_error(self, "Không tạo được file báo cáo hóa đơn")
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(csv_path))
        show_info(self, f"Đã xuất danh sách hóa đơn:\n{csv_path}")

    def _fill_table(self) -> None:
        self.table.setRowCount(len(self.filtered_invoices))
        for row_index, invoice in enumerate(self.filtered_invoices):
            values = [
                str(invoice.get("invoice_code", "")),
                self._customer_cell_text(invoice),
                self._money(invoice.get("total_amount", 0)),
                "",
                self._date_time_text(invoice.get("created_at")),
                "",
                "",
            ]
            for column, value in enumerate(values):
                if column == 3:
                    self.table.setCellWidget(row_index, column, self._payment_badge(invoice.get("payment_method")))
                elif column == 5:
                    self.table.setCellWidget(row_index, column, self._status_badge(invoice.get("status", "paid")))
                elif column == 6:
                    self.table.setCellWidget(row_index, column, self._actions_cell(invoice))
                else:
                    self._set_item(row_index, column, value, column == 0)
            self.table.setRowHeight(row_index, 92)

    def _set_item(self, row: int, column: int, value: str, accent: bool = False) -> None:
        item = QTableWidgetItem(value)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        if accent:
            item.setForeground(QColor("#5c0bdc"))
        self.table.setItem(row, column, item)

    def _payment_badge(self, method: str) -> QWidget:
        labels = {
            "cash": ("Tiền mặt", "#343149", "#edf0ff"),
            "bank_transfer": ("Chuyển khoản", "#087d55", "#d8fae8"),
            "card": ("Thẻ", "#5c0bdc", "#eee8ff"),
        }
        text, color, bg = labels.get(method, (str(method).title(), "#343149", "#edf0ff"))
        return self._pill(text, color, bg)

    def _status_badge(self, status: str) -> QWidget:
        if status == "pending":
            return self._pill("Cho thanh toan", "#9a5b00", "#fff1cf")
        if status == "cancelled":
            return self._pill("Da huy", "#b42318", "#ffe1dc")
        return self._pill("Hoàn tất", "#087d55", "#d8fae8")

    def _pill(self, text: str, color: str, bg: str) -> QWidget:
        wrapper = QWidget()
        wrapper.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        wrapper.setAutoFillBackground(False)
        wrapper.setStyleSheet("background: transparent; border: none;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel(text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(f"background: {bg}; color: {color}; border-radius: 12px; padding: 6px 10px;")
        layout.addWidget(badge)
        return wrapper

    def _actions_cell(self, invoice: dict[str, Any]) -> QWidget:
        wrapper = QWidget()
        wrapper.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        wrapper.setAutoFillBackground(False)
        wrapper.setStyleSheet("background: transparent; border: none;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        view = QPushButton("Xem")
        view.setObjectName("ActionButton")
        view.clicked.connect(lambda _checked=False, item=invoice: self._select_invoice(item))
        print_btn = QPushButton("In")
        print_btn.setObjectName("ActionButton")
        print_btn.clicked.connect(lambda _checked=False, item=invoice: self._print_invoice_pdf(item))
        layout.addWidget(view)
        layout.addWidget(print_btn)
        return wrapper

    def _select_invoice(self, invoice: dict[str, Any]) -> None:
        self.selected_invoice = invoice
        self._refresh_details()

    def _print_invoice_pdf(self, invoice: dict[str, Any]) -> None:
        invoice_id = invoice.get("id")
        if not invoice_id:
            show_error(self, "Không tìm thấy mã hóa đơn để in")
            return

        response = self.report_controller.export_invoice_pdf(int(invoice_id))
        if not response.success:
            show_error(self, response.message)
            return

        pdf_path = str(response.data or "").strip()
        if not pdf_path:
            show_error(self, "Không tạo được file PDF hóa đơn")
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(pdf_path))
        show_info(self, f"Đã tạo file PDF hóa đơn:\n{pdf_path}")

    def _refresh_metrics(self) -> None:
        total = len(self.invoices)
        paid_invoices = [invoice for invoice in self.invoices if invoice.get("status", "paid") == "paid"]
        today_count = sum(1 for invoice in paid_invoices if self._as_date(invoice.get("created_at")) == date.today())
        total_revenue = sum((self._to_decimal(invoice.get("total_amount", 0)) for invoice in paid_invoices), Decimal("0"))
        member_revenue = sum(
            (
                self._to_decimal(invoice.get("total_amount", 0))
                for invoice in paid_invoices
                if not self._is_guest(invoice)
            ),
            Decimal("0"),
        )
        guest_revenue = total_revenue - member_revenue
        self.metric_value_labels["count"].setText(self._format_count(total))
        self.metric_value_labels["today"].setText(str(today_count))
        self.metric_value_labels["revenue"].setText(self._money_compact(total_revenue))
        self.metric_value_labels["member"].setText(self._money_compact(member_revenue))
        self.metric_value_labels["guest"].setText(self._money_compact(guest_revenue))

    def _refresh_revenue_trend(self) -> None:
        if not hasattr(self, "trend_layout"):
            return
        self._clear_layout(self.trend_layout)
        title = QLabel("Doanh thu hôm nay")
        title.setObjectName("PanelTitle")
        self.trend_layout.addWidget(title)
        values = [float(self._to_decimal(invoice.get("total_amount", 0))) for invoice in self.invoices[:4]]
        self.trend_layout.addWidget(RevenueBarChart(values))

    def _refresh_payment_methods(self) -> None:
        if not hasattr(self, "payment_layout"):
            return
        self._clear_layout(self.payment_layout)
        title = QLabel("Phương thức thanh toán")
        title.setObjectName("PanelTitle")
        self.payment_layout.addWidget(title)
        counts = {
            "Tiền mặt": sum(1 for invoice in self.invoices if invoice.get("payment_method") == "cash"),
            "Chuyển khoản": sum(1 for invoice in self.invoices if invoice.get("payment_method") == "bank_transfer"),
            "Thẻ": sum(1 for invoice in self.invoices if invoice.get("payment_method") == "card"),
        }
        values = [
            ("Tiền mặt", counts["Tiền mặt"], "#dfe5ff"),
            ("Chuyển khoản", counts["Chuyển khoản"], "#5c0bdc"),
            ("Thẻ", counts["Thẻ"], "#5ee4a8"),
        ]
        row = QHBoxLayout()
        row.addWidget(PaymentDonutChart(values), 1)
        legend = QVBoxLayout()
        total = sum(counts.values()) or 1
        for label, count, color in values:
            percent = int(round(count / total * 100))
            legend.addWidget(self._legend_row(label, f"{percent}%", color))
        row.addLayout(legend, 1)
        self.payment_layout.addLayout(row)

    def _refresh_details(self) -> None:
        if not hasattr(self, "details_layout"):
            return
        self._clear_layout(self.details_layout)
        title_row = QHBoxLayout()
        title = QLabel("Chi tiết hóa đơn")
        title.setObjectName("PanelTitle")
        status = QLabel("Hoàn tất")
        status.setStyleSheet("background: #d8fae8; color: #087d55; border-radius: 12px; padding: 6px 10px;")
        title_row.addWidget(title)
        title_row.addStretch()
        title_row.addWidget(status)
        self.details_layout.addLayout(title_row)

        invoice = self.selected_invoice
        if invoice is None:
            empty = QLabel("Chọn một hóa đơn để xem chi tiết")
            empty.setStyleSheet("color: #6d6878;")
            self.details_layout.addWidget(empty)
            return

        code = QLabel(str(invoice.get("invoice_code", "")))
        code.setStyleSheet("font-size: 23px; font-weight: 950; color: #5c0bdc;")
        self.details_layout.addWidget(code)
        self.details_layout.addWidget(QLabel(self._date_time_text(invoice.get("created_at"))))
        detail_rows = [
            ("Thu ngân:", invoice.get("staff_name", "-")),
            ("Khách hàng:", invoice.get("customer_name", "Khách lẻ")),
            ("SĐT:", self._customer_phone_text(invoice)),
            ("Thanh toán:", self._payment_text(invoice.get("payment_method"))),
        ]
        discount_amount = self._to_decimal(invoice.get("discount_amount", 0))
        if discount_amount > Decimal("0"):
            detail_rows.extend(
                [
                    ("Tạm tính:", self._money(invoice.get("subtotal_amount") or invoice.get("total_amount", 0))),
                    (f"Giảm giá ({self._discount_percent_text(invoice)}):", f"-{self._money(discount_amount)}"),
                ]
            )
        detail_rows.append(("Tổng tiền:", self._money(invoice.get("total_amount", 0))))

        for label, value in detail_rows:
            self.details_layout.addWidget(self._detail_row(label, str(value)))
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: #d8d1e7;")
        self.details_layout.addWidget(line)
        self.details_layout.addWidget(self._invoice_items_widget(invoice))
        self.details_layout.addStretch()

    def _detail_row(self, label_text: str, value_text: str) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        label = QLabel(label_text)
        label.setStyleSheet("color: #4b465d;")
        value = QLabel(value_text)
        value.setAlignment(Qt.AlignmentFlag.AlignRight)
        value.setWordWrap(True)
        layout.addWidget(label)
        layout.addWidget(value, 1)
        return row

    def _invoice_items_widget(self, invoice: dict[str, Any]) -> QWidget:
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        title = QLabel("Sản phẩm")
        title.setStyleSheet("font-weight: 900; color: #111426;")
        layout.addWidget(title)

        items, error = self._load_invoice_items(invoice)
        if error:
            message = QLabel(error)
            message.setWordWrap(True)
            message.setStyleSheet("color: #bd2446;")
            layout.addWidget(message)
        elif not items:
            empty = QLabel("Hóa đơn chưa có chi tiết sản phẩm")
            empty.setWordWrap(True)
            empty.setStyleSheet("color: #6d6878;")
            layout.addWidget(empty)
        else:
            layout.addWidget(self._invoice_items_header())
            for item in items:
                layout.addWidget(self._invoice_item_row(item))

        layout.addStretch()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setMinimumHeight(160)
        scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollArea > QWidget > QWidget { background: transparent; }"
        )
        scroll.setWidget(content)
        return scroll

    def _load_invoice_items(self, invoice: dict[str, Any]) -> tuple[list[dict[str, Any]], str]:
        cached = invoice.get("_detail_items")
        if cached is not None:
            return cached, ""

        invoice_id = invoice.get("id")
        if not invoice_id:
            return [], "Không tìm thấy mã hóa đơn"

        response = self.report_controller.get_invoice_details(int(invoice_id))
        if not response.success:
            return [], response.message

        items = response.data or []
        invoice["_detail_items"] = items
        return items, ""

    def _invoice_items_header(self) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        name = QLabel("Tên sản phẩm")
        qty = QLabel("SL")
        total = QLabel("Thành tiền")
        for label in (name, qty, total):
            label.setStyleSheet("font-size: 11px; font-weight: 850; color: #6d6878;")
        qty.setFixedWidth(32)
        qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total.setMinimumWidth(82)
        total.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(name, 1)
        layout.addWidget(qty)
        layout.addWidget(total)
        return row

    def _invoice_item_row(self, item: dict[str, Any]) -> QWidget:
        row = QWidget()
        row.setStyleSheet("background: transparent; border-bottom: 1px solid #f0edf6;")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 4, 0, 6)
        layout.setSpacing(8)

        code = str(item.get("product_code", "") or "").strip()
        name_text = str(item.get("name", "") or "Sản phẩm").strip()
        product_name = f"{code} - {name_text}" if code else name_text
        name = QLabel(f"{product_name}\n{self._money(item.get('price', 0))}")
        name.setWordWrap(True)
        name.setStyleSheet("color: #111426;")

        quantity = QLabel(str(int(item.get("quantity", 0) or 0)))
        quantity.setFixedWidth(32)
        quantity.setAlignment(Qt.AlignmentFlag.AlignCenter)
        quantity.setStyleSheet("color: #111426; font-weight: 850;")

        subtotal = QLabel(self._money(item.get("subtotal", 0)))
        subtotal.setMinimumWidth(82)
        subtotal.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        subtotal.setStyleSheet("color: #111426; font-weight: 850;")

        layout.addWidget(name, 1)
        layout.addWidget(quantity)
        layout.addWidget(subtotal)
        return row

    def _legend_row(self, label: str, value: str, color: str) -> QWidget:
        row = QWidget()
        row.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(8)
        dot = QLabel()
        dot.setFixedSize(10, 10)
        dot.setStyleSheet(f"background: {color}; border-radius: 5px;")
        text = QLabel(f"{label} ({value})")
        layout.addWidget(dot)
        layout.addWidget(text)
        layout.addStretch()
        return row

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child = item.layout()
            if widget:
                widget.deleteLater()
            elif child:
                self._clear_layout(child)

    def _customer_cell_text(self, invoice: dict[str, Any]) -> str:
        customer = str(invoice.get("customer_name", "Khách lẻ") or "Khách lẻ")
        phone = self._customer_phone_text(invoice)
        return f"{customer}\n{phone}"

    def _customer_phone_text(self, invoice: dict[str, Any]) -> str:
        phone = str(invoice.get("customer_phone", "") or "").strip()
        return phone or "--"

    def _discount_percent_text(self, invoice: dict[str, Any]) -> str:
        percent = self._to_decimal(invoice.get("discount_percent", 0))
        if percent == percent.to_integral_value():
            return f"{int(percent)}%"
        return f"{percent.normalize()}%"

    def _is_guest(self, invoice: dict[str, Any]) -> bool:
        customer = str(invoice.get("customer_name", "")).casefold()
        return customer in {"guest", "khach le", "khach lẻ", ""}

    def _payment_text(self, method: str) -> str:
        labels = {"cash": "Tiền mặt", "bank_transfer": "Chuyển khoản", "card": "Thẻ"}
        return labels.get(method, str(method).title())

    def _date_time_text(self, value: Any) -> str:
        if hasattr(value, "strftime"):
            return value.strftime("%H:%M - %d/%m/%Y")
        return str(value or "-")

    def _as_date(self, value: Any) -> date | None:
        if hasattr(value, "date"):
            return value.date()
        return None

    def _parse_date(self, value: str) -> date | None:
        value = (value or "").strip()
        if not value:
            return None
        for fmt in ["%m/%d/%Y", "%d/%m/%Y", "%Y-%m-%d"]:
            try:
                return datetime.strptime(value, fmt).date()
            except ValueError:
                continue
        return None

    def _format_count(self, value: Any) -> str:
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return "0"

    def _money(self, value: Any) -> str:
        amount = self._to_decimal(value)
        return f"{int(amount):,}"

    def _money_compact(self, value: Any) -> str:
        amount = self._to_decimal(value)
        if amount >= Decimal("1000000"):
            return f"{float(amount / Decimal('1000000')):.1f}M"
        if amount >= Decimal("1000"):
            return f"{float(amount / Decimal('1000')):.0f}k"
        return str(int(amount))

    def _to_decimal(self, value: Any) -> Decimal:
        try:
            return Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0")
