from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from PyQt6.QtCore import QTimer, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.sale_controller import SaleController
from app.utils.payment_voice import speak_payment_received_async
from app.views.ui_helpers import add_shadow, apply_app_style, show_error, show_info


PENDING_INVOICE_STYLESHEET = """
QWidget#PendingInvoiceRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#PendingTitle {
    color: #0b1022;
    font-size: 34px;
    font-weight: 950;
}
QLabel#PendingSubtitle {
    color: #373447;
    font-size: 14px;
}
QFrame#PendingPanel {
    background: #ffffff;
    border: 1px solid #f0edf8;
    border-radius: 18px;
}
QFrame#MetricCard {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 16px;
}
QLabel#MetricTitle {
    color: #6a6378;
    font-size: 12px;
    font-weight: 800;
}
QLabel#MetricValue {
    color: #5c0bdc;
    font-size: 24px;
    font-weight: 950;
}
QTableWidget {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 14px;
    gridline-color: #eee9f6;
    selection-background-color: #eee8ff;
    color: #111426;
}
QHeaderView::section {
    background: #f3efff;
    color: #1b1730;
    border: none;
    padding: 10px;
    font-weight: 900;
}
QPushButton#PrimaryButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 14px;
    font-weight: 900;
}
QPushButton#PrimaryButton:hover {
    background: #4f0abd;
}
QPushButton#OutlineButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #d4c3ff;
    border-radius: 10px;
    padding: 10px 14px;
    font-weight: 900;
}
QPushButton#OutlineButton:hover {
    background: #f4efff;
}
QLabel#StatusPending {
    background: #fff1cf;
    color: #9a5b00;
    border-radius: 11px;
    padding: 5px 9px;
    font-weight: 900;
}
"""


class PendingInvoiceWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = SaleController()
        self.pending_invoices: list[dict[str, Any]] = []

        self.setWindowTitle("Hoa don dang cho")
        self.resize(1080, 720)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + PENDING_INVOICE_STYLESHEET)
        self._build_ui()
        self.reload_pending_invoices()

        self.sync_timer = QTimer(self)
        self.sync_timer.timeout.connect(self.sync_paid_invoices)
        self.sync_timer.start(3000)

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("PendingInvoiceRoot")
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(18)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("Hóa đơn đang chờ")
        title.setObjectName("PendingTitle")
        subtitle = QLabel("Theo dõi phiếu tạm tính chuyển khoản, in lại QR và hoàn tất khi tiền đã vào.")
        subtitle.setObjectName("PendingSubtitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box, 1)

        refresh = QPushButton("Làm mới")
        refresh.setObjectName("OutlineButton")
        refresh.clicked.connect(self.reload_pending_invoices)
        header.addWidget(refresh)
        sync = QPushButton("Kiểm tra SePay")
        sync.setObjectName("PrimaryButton")
        sync.clicked.connect(self.sync_paid_invoices)
        header.addWidget(sync)
        layout.addLayout(header)

        metric_row = QHBoxLayout()
        self.count_value = self._metric_card(metric_row, "Đơn đang chờ", "0")
        self.amount_value = self._metric_card(metric_row, "Tổng tiền chờ", "0 VND")
        layout.addLayout(metric_row)

        panel = QFrame()
        panel.setObjectName("PendingPanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 18, 18, 18)
        panel_layout.setSpacing(12)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["Mã đơn", "Khách hàng", "Số tiền", "Thanh toán", "Trạng thái", "Ngày tạo", "Thao tác"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        panel_layout.addWidget(self.table)
        layout.addWidget(panel, 1)
        add_shadow(panel)

        self.setCentralWidget(root)

    def _metric_card(self, parent: QHBoxLayout, title: str, value: str) -> QLabel:
        card = QFrame()
        card.setObjectName("MetricCard")
        card.setMinimumHeight(96)
        box = QVBoxLayout(card)
        box.setContentsMargins(18, 14, 18, 14)
        box.setSpacing(6)
        title_label = QLabel(title)
        title_label.setObjectName("MetricTitle")
        value_label = QLabel(value)
        value_label.setObjectName("MetricValue")
        box.addWidget(title_label)
        box.addWidget(value_label)
        parent.addWidget(card)
        add_shadow(card)
        return value_label

    def reload_pending_invoices(self) -> None:
        response = self.controller.list_pending_invoices(200)
        if not response.success:
            show_error(self, response.message or "Không tải được hóa đơn đang chờ")
            self.pending_invoices = []
        else:
            self.pending_invoices = response.data or []
        self._render_table()

    def sync_paid_invoices(self) -> None:
        response = self.controller.complete_matching_pending_invoices()
        if not response.success:
            return
        completed = response.data or []
        if completed:
            for invoice in completed:
                speak_payment_received_async(invoice.get("total_amount", 0))
            show_info(self, f"Đã tự hoàn tất {len(completed)} hóa đơn có giao dịch khớp.")
        self.reload_pending_invoices()

    def _render_table(self) -> None:
        self.table.setRowCount(len(self.pending_invoices))
        total_amount = Decimal("0")
        for row_index, invoice in enumerate(self.pending_invoices):
            total_amount += self._to_decimal(invoice.get("total_amount", 0))
            values = [
                str(invoice.get("invoice_code", "")),
                self._customer_text(invoice),
                self._money(invoice.get("total_amount", 0)),
                self._payment_text(invoice.get("payment_method")),
                "",
                str(invoice.get("created_at", "")),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 2:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row_index, column, item)

            self.table.setCellWidget(row_index, 4, self._status_badge())
            self.table.setCellWidget(row_index, 6, self._actions_cell(invoice))
            self.table.setRowHeight(row_index, 58)

        self.count_value.setText(str(len(self.pending_invoices)))
        self.amount_value.setText(self._money(total_amount))

    def _actions_cell(self, invoice: dict[str, Any]) -> QWidget:
        wrapper = QWidget()
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        print_button = QPushButton("In lại")
        print_button.setObjectName("OutlineButton")
        print_button.clicked.connect(lambda _checked=False, item=invoice: self.reprint_invoice(item))
        complete_button = QPushButton("Hoàn tất")
        complete_button.setObjectName("PrimaryButton")
        complete_button.clicked.connect(lambda _checked=False, item=invoice: self.complete_invoice(item))
        layout.addWidget(print_button)
        layout.addWidget(complete_button)
        return wrapper

    def _status_badge(self) -> QWidget:
        wrapper = QWidget()
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label = QLabel("Chờ thanh toán")
        label.setObjectName("StatusPending")
        layout.addWidget(label)
        return wrapper

    def reprint_invoice(self, invoice: dict[str, Any]) -> None:
        invoice_id = invoice.get("id")
        if not invoice_id:
            return
        response = self.controller.reprint_pending_invoice(int(invoice_id))
        if not response.success:
            show_error(self, response.message or "Không in lại được phiếu tạm tính")
            return
        pdf_path = str(response.data or "")
        if pdf_path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(pdf_path))
        show_info(self, f"Đã tạo lại phiếu tạm tính:\n{pdf_path}")

    def complete_invoice(self, invoice: dict[str, Any]) -> None:
        invoice_id = invoice.get("id")
        if not invoice_id:
            return
        response = self.controller.complete_pending_invoice(int(invoice_id))
        if not response.success:
            show_error(self, response.message or "Không hoàn tất được hóa đơn")
            return
        data = response.data or {}
        speak_payment_received_async(data.get("total_amount", invoice.get("total_amount", 0)))
        show_info(self, f"Đã hoàn tất hóa đơn: {data.get('invoice_code')}")
        self.reload_pending_invoices()

    def _customer_text(self, invoice: dict[str, Any]) -> str:
        name = str(invoice.get("customer_name") or "Khách lẻ")
        phone = str(invoice.get("customer_phone") or "").strip()
        return f"{name} - {phone}" if phone else name

    def _payment_text(self, method: Any) -> str:
        labels = {
            "cash": "Tiền mặt",
            "bank_transfer": "Chuyển khoản",
            "card": "Thẻ",
        }
        return labels.get(str(method or ""), str(method or ""))

    def _money(self, value: Any) -> str:
        return f"{int(self._to_decimal(value)):,} VND"

    def _to_decimal(self, value: Any) -> Decimal:
        try:
            return Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0")
