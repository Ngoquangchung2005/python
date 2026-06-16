from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QTimer, QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPixmap
from PyQt6.QtWidgets import (
    QButtonGroup,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.controllers.category_controller import CategoryController
from app.controllers.product_controller import ProductController
from app.controllers.sale_controller import SaleController
from app.core.constants import PAYMENT_BANK_TRANSFER, PAYMENT_CARD, PAYMENT_CASH
from app.utils.formatters import format_rank
from app.utils.payment_qr import (
    build_local_qr_payload,
    build_payment_reference,
    fetch_vietqr_png,
    get_payment_account,
    make_qr_png_bytes,
)
from app.utils.payment_voice import speak_payment_received_async
from app.services.sepay_webhook_server import find_matching_sepay_transaction
from app.views.scanner_dialog import scan_codes_with_dialog
from app.views.ui_helpers import apply_app_style, get_value, show_error, show_info, show_response


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"
PRODUCT_GRID_COLUMNS = 3
PRODUCT_IMAGE_SIZE = QSize(146, 104)


SALE_STYLESHEET = """
QWidget#SaleRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#SaleBrand {
    color: #080b1d;
    font-size: 22px;
    font-weight: 950;
}
QLabel#SaleBrandAccent {
    color: #5c0bdc;
    font-size: 22px;
    font-weight: 950;
}
QFrame#SalePanel {
    background: #ffffff;
    border: 1px solid #ebe6f4;
    border-radius: 18px;
}
QLabel#PanelTitle {
    color: #080b1d;
    font-size: 20px;
    font-weight: 950;
}
QPushButton#CategoryTab {
    background: #f5f2ff;
    color: #231f34;
    border: 1px solid transparent;
    border-radius: 12px;
    padding: 9px 16px;
    font-size: 14px;
    font-weight: 800;
}
QPushButton#CategoryTab:checked {
    background: #efe7ff;
    color: #5c0bdc;
    border: 1px solid #5c0bdc;
}
QFrame#ProductCard {
    background: #ffffff;
    border: 1px solid #ece7f5;
    border-radius: 14px;
}
QFrame#ProductCard:hover {
    border: 1px solid #c8b7ff;
    background: #fcfbff;
}
QPushButton#AddButton, QPushButton#CheckoutButton, QPushButton#PaymentPrimaryButton {
    background: #5c1bd6;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 11px 16px;
    font-weight: 900;
}
QPushButton#AddButton:hover, QPushButton#CheckoutButton:hover, QPushButton#PaymentPrimaryButton:hover {
    background: #4d12bf;
}
QPushButton#AddButton {
    padding: 6px 10px;
    font-size: 12px;
    min-height: 32px;
}
QPushButton#ProductQtyButton, QToolButton#ProductQtyButton {
    background: #f7f3ff;
    color: #5c0bdc;
    border: 1px solid #d8cdfa;
    border-radius: 15px;
    padding: 0px;
    min-width: 30px;
    max-width: 30px;
    min-height: 30px;
    max-height: 30px;
    font-size: 16px;
    font-weight: 950;
}
QPushButton#ProductQtyButton:hover, QToolButton#ProductQtyButton:hover {
    background: #ede5ff;
    border: 1px solid #bda8ff;
}
QPushButton#ProductQtyButton:pressed, QToolButton#ProductQtyButton:pressed {
    background: #5c0bdc;
    color: #ffffff;
}
QLabel#ProductQtyLabel {
    color: #111426;
    font-size: 12px;
    font-weight: 900;
}
QPushButton#CheckoutButton {
    font-size: 18px;
    padding: 17px;
}
QLineEdit#BarcodeInput {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 14px;
    padding: 12px 16px;
    color: #363044;
    font-size: 15px;
}
QLabel#MemberLabel {
    background: #f8f5ff;
    color: #4d485e;
    border: 1px solid #eee6ff;
    border-radius: 12px;
    padding: 8px 10px;
    font-weight: 750;
}
QPushButton#MemberButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #d8cdfa;
    border-radius: 12px;
    padding: 10px 12px;
    font-weight: 850;
}
QLineEdit#BarcodeInput:focus {
    border: 2px solid #5c0bdc;
}
QLabel#LastScannedCode {
    background: #f8f5ff;
    color: #4d485e;
    border: 1px dashed #d8cdfa;
    border-radius: 10px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 800;
}
QPushButton#ScanButton {
    background: #6d28d9;
    color: #ffffff;
    border: 7px solid #dfd2ff;
    border-radius: 33px;
    font-size: 15px;
    font-weight: 950;
}
QFrame#CartHeader {
    background: #f4f1ff;
    border: none;
    border-radius: 10px;
}
QFrame#CartRow {
    background: #ffffff;
    border-bottom: 1px solid #eee9f6;
}
QFrame#CartSummary {
    background: #f8f5ff;
    border: 1px solid #eee6ff;
    border-radius: 14px;
}
QFrame#QtyControl {
    background: #fbfaff;
    border: 1px solid #eee6ff;
    border-radius: 19px;
}
QPushButton#QtyButton, QToolButton#QtyButton {
    background: #f7f3ff;
    color: #5c0bdc;
    border: 1px solid #d8cdfa;
    border-radius: 15px;
    padding: 0px;
    min-width: 30px;
    max-width: 30px;
    min-height: 30px;
    max-height: 30px;
    font-size: 16px;
    font-weight: 950;
}
QPushButton#QtyButton:hover, QToolButton#QtyButton:hover {
    background: #ede5ff;
    border: 1px solid #bda8ff;
}
QPushButton#QtyButton:pressed, QToolButton#QtyButton:pressed {
    background: #5c0bdc;
    color: #ffffff;
}
QPushButton#DeleteButton {
    background: #fff1ee;
    color: #bd3500;
    border: none;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 900;
}
QFrame#PaymentCard {
    background: #ffffff;
    border: 1px solid #d8d1e7;
    border-radius: 18px;
}
QLabel#PaymentTitle {
    color: #30284e;
    font-size: 25px;
    font-weight: 950;
}
QLabel#PaymentTotal {
    background: #f8f6ff;
    border: 1px solid #dcd6eb;
    border-radius: 10px;
    color: #6842c9;
    font-size: 30px;
    font-weight: 950;
    padding: 24px;
}
QPushButton#PaymentMethod {
    background: #ffffff;
    color: #211a34;
    border: 1px solid #d8d1e7;
    border-radius: 9px;
    padding: 16px;
    font-size: 15px;
    font-weight: 760;
}
QPushButton#PaymentMethod:checked {
    color: #5c32b9;
    border: 2px solid #6a36d6;
    background: #faf7ff;
}
QPushButton#PaymentPrintButton {
    background: #6740d9;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 14px;
    font-size: 15px;
}
"""


class QRPreview(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedSize(170, 170)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        painter.fillRect(self.rect(), QColor("#ffffff"))
        cell = self.width() // 17
        pattern = [
            "11111110010111111",
            "10000010100100001",
            "10111010011101101",
            "10111010101101101",
            "10111011100101101",
            "10000010010100001",
            "11111110101011111",
            "00000000110000000",
            "10110111100101101",
            "01101000111110010",
            "11011110100011101",
            "00101011101100110",
            "11101100111010111",
            "10000010100100101",
            "10111011101111101",
            "10001000101010001",
            "11111110111110111",
        ]
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#050505"))
        for y, row in enumerate(pattern):
            for x, value in enumerate(row):
                if value == "1":
                    painter.drawRect(x * cell + 2, y * cell + 2, cell, cell)


class SaleWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.controller = SaleController()
        self.product_controller = ProductController()
        self.category_controller = CategoryController()
        self.products: list[Any] = []
        self.filtered_products: list[Any] = []
        self.categories: list[Any] = []
        self.category_names: dict[int, str] = {}
        self.cart_items: list[dict] = []
        self.pending_invoices: list[dict[str, Any]] = []
        self.product_card_quantities: dict[str, int] = {}
        self.product_card_quantity_labels: dict[str, QLabel] = {}
        self.current_customer = None
        self.active_category_id = None

        self.setWindowTitle("SuperPOS - Bán hàng")
        self.resize(1240, 760)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + SALE_STYLESHEET)
        self._build_ui()
        self.reload_products()
        self._refresh_cart()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("SaleRoot")
        root.setStyleSheet(SALE_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(22, 18, 22, 20)
        layout.setSpacing(18)

        layout.addWidget(self._brand_header())

        body = QHBoxLayout()
        body.setSpacing(18)
        body.addWidget(self._quick_select_panel(), 6)
        body.addWidget(self._cart_panel(), 5)
        layout.addLayout(body, 1)
        self.setCentralWidget(root)

    def _brand_header(self) -> QWidget:
        wrapper = QWidget()
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        label = QLabel('<span style="font-weight:950;">SuperPOS </span><span style="color:#5c0bdc; font-weight:950;">Bán hàng</span>')
        label.setObjectName("SaleBrand")
        layout.addWidget(label)
        layout.addStretch()
        return wrapper

    def _quick_select_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("SalePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Chọn nhanh sản phẩm")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        self.category_tabs = QWidget()
        self.category_tab_layout = QHBoxLayout(self.category_tabs)
        self.category_tab_layout.setContentsMargins(0, 0, 0, 0)
        self.category_tab_layout.setSpacing(8)
        self.category_button_group = QButtonGroup(self)
        self.category_button_group.setExclusive(True)
        layout.addWidget(self.category_tabs)

        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: #ebe6f4;")
        layout.addWidget(line)

        self.product_scroll = QScrollArea()
        self.product_scroll.setWidgetResizable(True)
        self.product_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.product_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.product_container = QWidget()
        self.product_grid = QGridLayout(self.product_container)
        self.product_grid.setContentsMargins(2, 2, 2, 2)
        self.product_grid.setHorizontalSpacing(12)
        self.product_grid.setVerticalSpacing(12)
        self.product_grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        for column in range(PRODUCT_GRID_COLUMNS):
            self.product_grid.setColumnStretch(column, 1)
        self.product_scroll.setWidget(self.product_container)
        layout.addWidget(self.product_scroll, 1)
        return panel

    def _cart_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("SalePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        title = QLabel("Giỏ hàng")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        scan_row = QHBoxLayout()
        self.product_code_input = QLineEdit()
        self.product_code_input.setObjectName("BarcodeInput")
        self.product_code_input.setPlaceholderText("Quét hoặc nhập mã Barcode / QR")
        self.product_code_input.returnPressed.connect(self.add_product)
        scan_button = QPushButton("QR")
        scan_button.setObjectName("ScanButton")
        scan_button.setFixedSize(66, 66)
        scan_icon = ICON_DIR / "scan.svg"
        if scan_icon.exists():
            scan_button.setIcon(QIcon(str(scan_icon)))
            scan_button.setIconSize(QSize(22, 22))
            scan_button.setText("")
        scan_button.clicked.connect(self.scan_code)
        scan_row.addWidget(self.product_code_input, 1)
        scan_row.addWidget(scan_button)
        layout.addLayout(scan_row)
        self.last_scanned_code_label = QLabel("Mã đang kiểm tra: -")
        self.last_scanned_code_label.setObjectName("LastScannedCode")
        self.last_scanned_code_label.setWordWrap(True)
        layout.addWidget(self.last_scanned_code_label)

        member_row = QHBoxLayout()
        self.customer_phone_input = QLineEdit()
        self.customer_phone_input.setObjectName("BarcodeInput")
        self.customer_phone_input.setPlaceholderText("SĐT hội viên để áp dụng giảm giá")
        self.customer_phone_input.returnPressed.connect(self.find_customer)
        find_member = QPushButton("Tìm")
        find_member.setObjectName("MemberButton")
        find_member.clicked.connect(self.find_customer)
        create_member = QPushButton("Tạo")
        create_member.setObjectName("MemberButton")
        create_member.clicked.connect(self.quick_create_customer)
        clear_member = QPushButton("Bỏ")
        clear_member.setObjectName("MemberButton")
        clear_member.clicked.connect(self.clear_customer)
        member_row.addWidget(self.customer_phone_input, 1)
        member_row.addWidget(find_member)
        member_row.addWidget(create_member)
        member_row.addWidget(clear_member)
        layout.addLayout(member_row)
        self.member_label = QLabel("Chưa chọn hội viên")
        self.member_label.setObjectName("MemberLabel")
        layout.addWidget(self.member_label)

        layout.addWidget(self._cart_header())

        self.cart_scroll = QScrollArea()
        self.cart_scroll.setWidgetResizable(True)
        self.cart_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.cart_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.cart_container = QWidget()
        self.cart_layout = QVBoxLayout(self.cart_container)
        self.cart_layout.setContentsMargins(0, 0, 0, 0)
        self.cart_layout.setSpacing(0)
        self.cart_scroll.setWidget(self.cart_container)
        layout.addWidget(self.cart_scroll, 1)

        summary = QFrame()
        summary.setObjectName("CartSummary")
        summary_layout = QHBoxLayout(summary)
        summary_layout.setContentsMargins(18, 12, 18, 12)
        self.cart_count_label = QLabel("0 mặt hàng")
        self.cart_count_label.setStyleSheet("color: #514b63; font-weight: 800;")
        total_box = QVBoxLayout()
        total_box.setSpacing(2)
        total_text = QLabel("Tổng thanh toán")
        total_text.setStyleSheet("color: #6a6378; font-size: 12px; font-weight: 750;")
        self.cart_discount_label = QLabel("Giảm giá hội viên: 0 VND")
        self.cart_discount_label.setStyleSheet("color: #087d55; font-size: 12px; font-weight: 850;")
        self.cart_discount_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.cart_total_label = QLabel("0 VND")
        self.cart_total_label.setStyleSheet("color: #5c0bdc; font-size: 22px; font-weight: 950;")
        self.cart_total_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        total_box.addWidget(total_text)
        total_box.addWidget(self.cart_discount_label)
        total_box.addWidget(self.cart_total_label)
        summary_layout.addWidget(self.cart_count_label)
        summary_layout.addStretch()
        summary_layout.addLayout(total_box)
        layout.addWidget(summary)

        checkout = QPushButton("Tiến hành thanh toán")
        checkout.setObjectName("CheckoutButton")
        checkout.clicked.connect(self.open_payment_dialog)
        layout.addWidget(checkout)
        return panel

    def _pending_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("SalePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        header = QHBoxLayout()
        title = QLabel("Hoa don dang cho")
        title.setObjectName("PanelTitle")
        refresh = QPushButton("Lam moi")
        refresh.setObjectName("MemberButton")
        refresh.clicked.connect(self.reload_pending_invoices)
        header.addWidget(title, 1)
        header.addWidget(refresh)
        layout.addLayout(header)

        self.pending_scroll = QScrollArea()
        self.pending_scroll.setWidgetResizable(True)
        self.pending_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.pending_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.pending_container = QWidget()
        self.pending_layout = QVBoxLayout(self.pending_container)
        self.pending_layout.setContentsMargins(0, 0, 0, 0)
        self.pending_layout.setSpacing(8)
        self.pending_scroll.setWidget(self.pending_container)
        layout.addWidget(self.pending_scroll, 1)
        return panel

    def reload_pending_invoices(self) -> None:
        response = self.controller.list_pending_invoices(30)
        self.pending_invoices = response.data or [] if response.success else []
        self._refresh_pending_invoices()

    def _refresh_pending_invoices(self) -> None:
        if not hasattr(self, "pending_layout"):
            return
        while self.pending_layout.count():
            item = self.pending_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        if not self.pending_invoices:
            empty = QLabel("Khong co hoa don dang cho")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setWordWrap(True)
            empty.setStyleSheet(
                "background: #fbfaff; color: #6d6878; border: 1px dashed #d9d2ea; "
                "border-radius: 14px; padding: 18px; font-size: 13px;"
            )
            self.pending_layout.addWidget(empty)
            self.pending_layout.addStretch()
            return

        for invoice in self.pending_invoices:
            self.pending_layout.addWidget(self._pending_invoice_card(invoice))
        self.pending_layout.addStretch()

    def _pending_invoice_card(self, invoice: dict[str, Any]) -> QFrame:
        card = QFrame()
        card.setObjectName("CartSummary")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        code = QLabel(str(invoice.get("invoice_code", "")))
        code.setStyleSheet("font-size: 14px; font-weight: 950; color: #111426;")
        total = QLabel(self._money(invoice.get("total_amount", 0)))
        total.setStyleSheet("font-size: 18px; font-weight: 950; color: #9a5b00;")
        customer = QLabel(str(invoice.get("customer_name") or "Khach le"))
        customer.setWordWrap(True)
        customer.setStyleSheet("font-size: 12px; font-weight: 750; color: #514b63;")
        status = QLabel("Cho thanh toan")
        status.setStyleSheet("background: #fff1cf; color: #9a5b00; border-radius: 9px; padding: 5px 8px; font-weight: 850;")

        actions = QHBoxLayout()
        print_button = QPushButton("In lai")
        print_button.setObjectName("MemberButton")
        print_button.clicked.connect(lambda _checked=False, item=invoice: self.reprint_pending_invoice(item))
        complete_button = QPushButton("Hoan tat")
        complete_button.setObjectName("AddButton")
        complete_button.clicked.connect(lambda _checked=False, item=invoice: self.complete_pending_invoice(item))
        actions.addWidget(print_button)
        actions.addWidget(complete_button)

        layout.addWidget(code)
        layout.addWidget(total)
        layout.addWidget(customer)
        layout.addWidget(status)
        layout.addLayout(actions)
        return card

    def _cart_header(self) -> QFrame:
        header = QFrame()
        header.setObjectName("CartHeader")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(12, 9, 12, 9)
        layout.setSpacing(12)
        columns = [
            ("Mặt hàng", None, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            ("Đơn giá", 104, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            ("SL", 106, Qt.AlignmentFlag.AlignCenter),
            ("Thành tiền", 116, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            ("", 48, Qt.AlignmentFlag.AlignCenter),
        ]
        for text, width, alignment in columns:
            label = QLabel(text)
            label.setStyleSheet("font-weight: 900; color: #111426;")
            label.setAlignment(alignment)
            if width is None:
                layout.addWidget(label, 1)
            else:
                label.setFixedWidth(width)
                layout.addWidget(label)
        return header

    def reload_products(self) -> None:
        category_response = self.category_controller.get_all()
        if category_response.success:
            self.categories = category_response.data or []
            self.category_names = {
                int(get_value(category, "id")): str(get_value(category, "name"))
                for category in self.categories
                if get_value(category, "id") is not None
            }
        else:
            self.categories = []
            self.category_names = {}

        product_response = self.product_controller.get_active_products()
        if not product_response.success:
            show_error(self, product_response.message)
            self.products = []
        else:
            self.products = product_response.data or []

        self._build_category_tabs()
        self.apply_product_filter()

    def _build_category_tabs(self) -> None:
        while self.category_tab_layout.count():
            item = self.category_tab_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        self.category_button_group = QButtonGroup(self)
        self.category_button_group.setExclusive(True)
        category_ids = [None, *[get_value(category, "id") for category in self.categories]]
        if self.active_category_id not in category_ids:
            self.active_category_id = category_ids[0]

        tab_sources = [None, *self.categories[:5]]
        for category in tab_sources:
            if category is None:
                text = "Tất cả"
                category_id = None
            else:
                text = str(get_value(category, "name"))
                category_id = get_value(category, "id")
            button = self._category_button(text, category_id)
            button.setChecked(category_id == self.active_category_id)
            self.category_tab_layout.addWidget(button)
        self.category_tab_layout.addStretch()

    def _category_button(self, text: str, category_id) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("CategoryTab")
        button.setCheckable(True)
        button.clicked.connect(lambda _checked=False, cid=category_id: self.set_category_filter(cid))
        self.category_button_group.addButton(button)
        return button

    def set_category_filter(self, category_id) -> None:
        self.active_category_id = category_id
        self.apply_product_filter()

    def apply_product_filter(self) -> None:
        if self.active_category_id is None:
            rows = self.products
        else:
            rows = [
                product
                for product in self.products
                if get_value(product, "category_id") == self.active_category_id
            ]
        self.filtered_products = rows
        self._render_product_grid()

    def _render_product_grid(self) -> None:
        while self.product_grid.count():
            item = self.product_grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        if not self.filtered_products:
            empty = QLabel("Không có sản phẩm trong danh mục này")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setMinimumHeight(280)
            empty.setStyleSheet(
                "background: #fbfaff; color: #6d6878; border: 1px dashed #d9d2ea; "
                "border-radius: 14px; padding: 24px; font-size: 15px;"
            )
            self.product_grid.addWidget(empty, 0, 0, 1, PRODUCT_GRID_COLUMNS)
            return

        for index, product in enumerate(self.filtered_products):
            row, column = divmod(index, PRODUCT_GRID_COLUMNS)
            self.product_grid.addWidget(self._product_card(product), row, column)

    def _product_card(self, product) -> QFrame:
        card = QFrame()
        card.setObjectName("ProductCard")
        card.setMinimumHeight(252)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        image = self._product_image(product)
        layout.addWidget(image, 0, Qt.AlignmentFlag.AlignCenter)

        name = QLabel(str(get_value(product, "name", "")))
        name.setWordWrap(True)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setStyleSheet("font-size: 13px; font-weight: 850; color: #080b1d;")
        price = QLabel(self._money(get_value(product, "price", 0)))
        price.setAlignment(Qt.AlignmentFlag.AlignCenter)
        price.setStyleSheet("font-size: 14px; font-weight: 950; color: #5c0bdc;")
        qty_row = self._product_quantity_control(product)
        add = QPushButton("Thêm vào giỏ")
        add.setObjectName("AddButton")
        add.setFixedSize(160, 34)
        add.clicked.connect(lambda _checked=False, item=product: self.add_product_by_code(item))
        layout.addWidget(name)
        layout.addWidget(price)
        layout.addLayout(qty_row)
        layout.addStretch()
        layout.addWidget(add, 0, Qt.AlignmentFlag.AlignCenter)
        return card

    def _product_quantity_control(self, product) -> QHBoxLayout:
        product_code = str(get_value(product, "product_code", ""))
        self.product_card_quantities.setdefault(product_code, 1)

        row = QHBoxLayout()
        row.setSpacing(6)
        row.addStretch()

        minus = self._quantity_button("−", "ProductQtyButton")
        minus.clicked.connect(
            lambda _checked=False, code=product_code: self.change_product_card_quantity(code, -1)
        )

        qty = QLabel(str(self.product_card_quantities[product_code]))
        qty.setObjectName("ProductQtyLabel")
        qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qty.setMinimumWidth(20)
        self.product_card_quantity_labels[product_code] = qty

        plus = self._quantity_button("+", "ProductQtyButton")
        plus.clicked.connect(
            lambda _checked=False, code=product_code: self.change_product_card_quantity(code, 1)
        )

        row.addWidget(minus)
        row.addWidget(qty)
        row.addWidget(plus)
        row.addStretch()
        return row

    def _quantity_button(self, text: str, object_name: str, size: int = 30) -> QToolButton:
        button = QToolButton()
        button.setObjectName(object_name)
        button.setText(text)
        button.setFixedSize(size, size)
        button.setMinimumSize(size, size)
        button.setMaximumSize(size, size)
        button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def _product_image(self, product) -> QLabel:
        label = QLabel()
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFixedSize(PRODUCT_IMAGE_SIZE)
        image_path = get_value(product, "image")
        if image_path and Path(str(image_path)).exists():
            pixmap = QPixmap(str(image_path))
            if not pixmap.isNull():
                label.setPixmap(
                    self._rounded_pixmap(
                        pixmap.scaled(
                            PRODUCT_IMAGE_SIZE,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation,
                        )
                    )
                )
                return label
        label.setText(self._initials(str(get_value(product, "name", ""))))
        label.setStyleSheet(
            "background: #efe8ff; color: #5c0bdc; border-radius: 12px; font-weight: 950;"
        )
        return label

    def _rounded_pixmap(self, pixmap: QPixmap, radius: int = 12) -> QPixmap:
        rounded = QPixmap(pixmap.size())
        rounded.fill(Qt.GlobalColor.transparent)

        painter = QPainter(rounded)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        path = QPainterPath()
        path.addRoundedRect(0, 0, pixmap.width(), pixmap.height(), radius, radius)
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, pixmap)
        painter.end()
        return rounded

    def add_product_by_code(self, product) -> None:
        product_code = str(get_value(product, "product_code", ""))
        quantity = self.product_card_quantities.get(product_code, 1)
        response = self.controller.add_product_to_cart(
            self.cart_items,
            product_code,
            quantity,
        )
        if not show_response(self, response):
            return
        self.cart_items = response.data or []
        self._refresh_cart()

    def add_product(self) -> None:
        product_code = self.product_code_input.text().strip()
        self._set_last_scanned_code(product_code)
        response = self.controller.add_product_to_cart(
            self.cart_items,
            product_code,
            1,
        )
        if not response.success:
            show_error(self, f"{response.message}\nMã đang kiểm tra: {product_code or '-'}")
            return
        if not show_response(self, response):
            return
        self.cart_items = response.data or []
        self.product_code_input.clear()
        self._refresh_cart()

    def scan_code(self) -> None:
        scan_codes_with_dialog(
            self,
            self._add_scanned_product_code,
            expected_codes=self._known_product_codes(),
        )

    def _add_scanned_product_code(self, code: str) -> None:
        if not code:
            return
        self.product_code_input.setText(str(code))
        self._set_last_scanned_code(str(code))
        self.add_product()

    def _known_product_codes(self) -> set[str]:
        return {
            str(get_value(product, "product_code", "")).strip()
            for product in self.products
            if str(get_value(product, "product_code", "")).strip()
        }

    def _set_last_scanned_code(self, code: str) -> None:
        if not hasattr(self, "last_scanned_code_label"):
            return
        clean_code = (code or "").strip()
        self.last_scanned_code_label.setText(f"Mã đang kiểm tra: {clean_code or '-'}")

    def change_item_quantity(self, product_code: str, delta: int) -> None:
        item = next((entry for entry in self.cart_items if entry["product_code"] == product_code), None)
        if item is None:
            return
        new_quantity = int(item["quantity"]) + delta
        if new_quantity <= 0:
            self.remove_item(product_code)
            return
        response = self.controller.update_cart_quantity(self.cart_items, product_code, new_quantity)
        if show_response(self, response):
            self.cart_items = response.data or []
            self._refresh_cart()

    def change_product_card_quantity(self, product_code: str, delta: int) -> None:
        current = self.product_card_quantities.get(product_code, 1)
        stock_limit = self._product_stock_limit(product_code)
        new_quantity = max(1, current + delta)
        if stock_limit > 0:
            new_quantity = min(new_quantity, stock_limit)
        self.product_card_quantities[product_code] = new_quantity
        label = self.product_card_quantity_labels.get(product_code)
        if label is not None:
            label.setText(str(new_quantity))

    def remove_item(self, product_code: str) -> None:
        response = self.controller.remove_from_cart(self.cart_items, product_code)
        if show_response(self, response):
            self.cart_items = response.data or []
            self._refresh_cart()

    def open_payment_dialog(self) -> None:
        if not self.cart_items:
            show_error(self, "Giỏ hàng đang trống")
            return

        summary = self._checkout_summary()
        invoice_code_response = self.controller.generate_invoice_code()
        invoice_code = invoice_code_response.data if invoice_code_response.success else ""
        dialog = PaymentProcessingDialog(self.cart_items, self._cart_total(), self, summary, invoice_code)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        payment_data = dialog.data()
        if payment_data.get("action") == "pending":
            self.create_pending_invoice(
                payment_data["payment_method"],
                payment_data.get("invoice_code"),
            )
            return
        self.checkout(
            payment_data["payment_method"],
            payment_data["customer_money"],
            payment_data.get("invoice_code"),
        )

    def create_pending_invoice(self, payment_method: str, invoice_code: str | None = None) -> None:
        customer_id = get_value(self.current_customer, "id") if self.current_customer else None
        response = self.controller.create_pending_invoice(
            self.cart_items,
            self.user.id,
            customer_id,
            payment_method,
            invoice_code,
        )
        if not response.success:
            show_error(self, response.message or "Khong tao duoc phieu tam tinh")
            return

        data = response.data or {}
        message = f"Da tao phieu tam tinh: {data.get('invoice_code')}"
        if data.get("pdf_path"):
            message += f"\nPDF: {data.get('pdf_path')}"
        show_info(self, message)
        self.cart_items = []
        self.current_customer = None
        if hasattr(self, "customer_phone_input"):
            self.customer_phone_input.clear()
        self._refresh_cart()
        self.reload_pending_invoices()

    def checkout(self, payment_method: str, customer_money, invoice_code: str | None = None) -> None:
        customer_id = get_value(self.current_customer, "id") if self.current_customer else None
        response = self.controller.checkout(
            self.cart_items,
            self.user.id,
            customer_id,
            customer_money,
            payment_method,
            invoice_code,
        )
        if not response.success:
            show_error(self, response.message or "Thanh toán không thành công")
            return

        data = response.data or {}
        message = f"Thanh toán thành công: {data.get('invoice_code')}"
        if data.get("pdf_path"):
            message += f"\nPDF: {data.get('pdf_path')}"
        speak_payment_received_async(data.get("total_amount", customer_money))
        self._show_payment_success_notice(message)
        self.cart_items = []
        self.current_customer = None
        if hasattr(self, "customer_phone_input"):
            self.customer_phone_input.clear()
        self._refresh_cart()
        self.reload_products()
        self.reload_pending_invoices()

    def complete_pending_invoice(self, invoice: dict[str, Any]) -> None:
        invoice_id = invoice.get("id")
        if not invoice_id:
            return
        response = self.controller.complete_pending_invoice(int(invoice_id))
        if not response.success:
            show_error(self, response.message or "Khong hoan tat duoc hoa don")
            return
        data = response.data or {}
        speak_payment_received_async(data.get("total_amount", invoice.get("total_amount", 0)))
        self._show_payment_success_notice(f"Thanh toan thanh cong: {data.get('invoice_code')}")
        self.reload_products()
        self.reload_pending_invoices()

    def reprint_pending_invoice(self, invoice: dict[str, Any]) -> None:
        invoice_id = invoice.get("id")
        if not invoice_id:
            return
        response = self.controller.reprint_pending_invoice(int(invoice_id))
        if not response.success:
            show_error(self, response.message or "Khong in lai duoc phieu tam tinh")
            return
        show_info(self, f"Da in lai phieu tam tinh\nPDF: {response.data}")

    def _sync_pending_payments(self) -> None:
        response = self.controller.complete_matching_pending_invoices()
        if response.success and response.data:
            for invoice in response.data:
                speak_payment_received_async(invoice.get("total_amount", 0))
            self.reload_products()
        self.reload_pending_invoices()

    def _show_payment_success_notice(self, message: str) -> None:
        notice = QMessageBox(self)
        notice.setIcon(QMessageBox.Icon.Information)
        notice.setWindowTitle("Thông báo")
        notice.setText(message)
        notice.setStandardButtons(QMessageBox.StandardButton.Ok)
        notice.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self._payment_success_notice = notice
        notice.finished.connect(lambda _result: setattr(self, "_payment_success_notice", None))
        notice.open()

    def find_customer(self) -> None:
        phone = self.customer_phone_input.text().strip() if hasattr(self, "customer_phone_input") else ""
        if not phone:
            show_error(self, "Vui lòng nhập số điện thoại hội viên")
            return
        response = self.controller.find_customer_by_phone(phone)
        if not response.success:
            show_error(self, response.message)
            return
        if response.data is None:
            show_error(self, "Không tìm thấy hội viên đang hoạt động")
            return
        self.current_customer = response.data
        self._refresh_cart()

    def quick_create_customer(self) -> None:
        phone = self.customer_phone_input.text().strip() if hasattr(self, "customer_phone_input") else ""
        dialog = QuickCustomerDialog(phone, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        data = dialog.data()
        response = self.controller.quick_create_customer(
            data["phone"],
            data["full_name"],
            data["email"],
        )
        if show_response(self, response):
            customer_response = self.controller.find_customer_by_phone(data["phone"])
            self.current_customer = customer_response.data if customer_response.success else None
            if hasattr(self, "customer_phone_input"):
                self.customer_phone_input.setText(data["phone"])
            self._refresh_cart()

    def clear_customer(self) -> None:
        self.current_customer = None
        if hasattr(self, "customer_phone_input"):
            self.customer_phone_input.clear()
        self._refresh_cart()

    def _refresh_cart(self) -> None:
        while self.cart_layout.count():
            item = self.cart_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        if hasattr(self, "cart_count_label"):
            total_quantity = sum(int(get_value(item, "quantity", 0) or 0) for item in self.cart_items)
            self.cart_count_label.setText(f"{total_quantity} mặt hàng")
        summary = self._checkout_summary()
        if hasattr(self, "cart_discount_label"):
            discount = self._to_decimal(summary.get("discount_amount", 0))
            percent = self._to_decimal(summary.get("discount_percent", 0))
            self.cart_discount_label.setText(
                f"Giảm giá hội viên ({percent:g}%): -{self._money(discount)}"
                if discount > 0
                else "Giảm giá hội viên: 0 VND"
            )
        if hasattr(self, "cart_total_label"):
            self.cart_total_label.setText(self._money(summary.get("total_amount", 0)))
        self._refresh_member_label()

        if not self.cart_items:
            empty = QLabel("Giỏ hàng đang trống")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(
                "background: #fbfaff; color: #6d6878; border: 1px dashed #d9d2ea; "
                "border-radius: 14px; padding: 28px; font-size: 15px;"
            )
            self.cart_layout.addWidget(empty)
            self.cart_layout.addStretch()
            return

        for item in self.cart_items:
            self.cart_layout.addWidget(self._cart_row(item))
        self.cart_layout.addStretch()

    def _cart_row(self, item: dict[str, Any]) -> QFrame:
        row = QFrame()
        row.setObjectName("CartRow")
        row.setMinimumHeight(78)
        layout = QHBoxLayout(row)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)

        item_box = QVBoxLayout()
        item_box.setContentsMargins(0, 0, 0, 0)
        item_box.setSpacing(0)
        name = QLabel(str(get_value(item, "name", "")))
        name.setWordWrap(True)
        name.setStyleSheet("font-size: 13px; font-weight: 850; color: #111426;")
        item_box.addWidget(name, 0, Qt.AlignmentFlag.AlignVCenter)

        unit = QLabel(self._money(get_value(item, "price", 0)))
        unit.setStyleSheet("font-size: 13px; font-weight: 750; color: #302d40;")
        unit.setFixedWidth(104)
        unit.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        qty_widget = QFrame()
        qty_widget.setObjectName("QtyControl")
        qty_widget.setFixedSize(106, 38)
        qty_box = QHBoxLayout(qty_widget)
        qty_box.setContentsMargins(4, 3, 4, 3)
        qty_box.setSpacing(6)
        qty_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        minus = self._quantity_button("−", "QtyButton", 30)
        minus.clicked.connect(lambda _checked=False, code=item["product_code"]: self.change_item_quantity(code, -1))
        qty = QLabel(str(get_value(item, "quantity", 0)))
        qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qty.setFixedWidth(24)
        qty.setStyleSheet("font-weight: 850; color: #111426;")
        plus = self._quantity_button("+", "QtyButton", 30)
        plus.clicked.connect(lambda _checked=False, code=item["product_code"]: self.change_item_quantity(code, 1))
        qty_box.addWidget(minus)
        qty_box.addWidget(qty)
        qty_box.addWidget(plus)

        total = QLabel(self._money(get_value(item, "subtotal", 0)))
        total.setStyleSheet("font-size: 13px; font-weight: 850; color: #111426;")
        total.setFixedWidth(116)
        total.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        delete = QPushButton("Xóa")
        delete.setObjectName("DeleteButton")
        delete.setFixedSize(48, 34)
        delete.clicked.connect(lambda _checked=False, code=item["product_code"]: self.remove_item(code))

        layout.addLayout(item_box, 1)
        layout.addWidget(unit)
        layout.addWidget(qty_widget)
        layout.addWidget(total)
        layout.addWidget(delete)
        return row

    def _cart_total(self) -> Decimal:
        summary = self._checkout_summary()
        return self._to_decimal(summary.get("total_amount", 0))

    def _checkout_summary(self) -> dict[str, Any]:
        customer_id = get_value(self.current_customer, "id") if self.current_customer else None
        response = self.controller.calculate_checkout_summary(self.cart_items, customer_id)
        if response.success:
            return response.data or {
                "subtotal": Decimal("0"),
                "discount_amount": Decimal("0"),
                "discount_percent": Decimal("0"),
                "total_amount": Decimal("0"),
            }
        return {
            "subtotal": self.controller.calculate_total(self.cart_items).data if self.cart_items else Decimal("0"),
            "discount_amount": Decimal("0"),
            "discount_percent": Decimal("0"),
            "total_amount": Decimal("0"),
        }

    def _refresh_member_label(self) -> None:
        if not hasattr(self, "member_label"):
            return
        if self.current_customer is None:
            self.member_label.setText("Chưa chọn hội viên")
            return
        name = get_value(self.current_customer, "full_name", "") or "Hội viên"
        phone = get_value(self.current_customer, "phone", "")
        rank = format_rank(str(get_value(self.current_customer, "rank_level", "")))
        points = int(get_value(self.current_customer, "points", 0) or 0)
        self.member_label.setText(f"{name} - {phone} - {rank} - {points:,} điểm")

    def _money(self, value: Any) -> str:
        amount = self._to_decimal(value)
        return f"{int(amount):,} VND"

    def _to_decimal(self, value: Any) -> Decimal:
        try:
            return Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0")

    def _product_stock_limit(self, product_code: str) -> int:
        for product in self.products:
            if str(get_value(product, "product_code", "")) == product_code:
                try:
                    return int(get_value(product, "quantity", 0) or 0)
                except (TypeError, ValueError):
                    return 0
        return 0

    def _initials(self, value: str) -> str:
        words = [word for word in value.split() if word]
        if not words:
            return "P"
        if len(words) == 1:
            return words[0][:2].upper()
        return f"{words[0][0]}{words[-1][0]}".upper()


class PaymentProcessingDialog(QDialog):
    def __init__(
        self,
        cart_items: list[dict[str, Any]],
        total: Decimal,
        parent=None,
        summary: dict[str, Any] | None = None,
        invoice_code: str | None = None,
    ):
        super().__init__(parent)
        self.cart_items = cart_items
        self.total = total
        self.summary = summary or {}
        self.payment_method = PAYMENT_BANK_TRANSFER
        self.payment_account = get_payment_account()
        self.invoice_code = (invoice_code or "").strip() or build_payment_reference(self.total)
        self.payment_reference = self.invoice_code
        self.confirmed_by_webhook = False
        self.result_action = "complete"
        self.auto_confirm_timer = QTimer(self)
        self.auto_confirm_timer.timeout.connect(self._check_auto_payment_confirmation)
        self.setWindowTitle("Thanh toán")
        self.resize(960, 560)
        self.setStyleSheet(SALE_STYLESHEET)
        self._build_ui()
        self.auto_confirm_timer.start(1000)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(38, 28, 38, 28)
        root.setSpacing(20)

        title = QLabel("XÁC NHẬN THANH TOÁN")
        title.setObjectName("PaymentTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        card = QFrame()
        card.setObjectName("PaymentCard")
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(28, 28, 28, 28)
        card_layout.setSpacing(30)

        left = QVBoxLayout()
        total = QLabel(f"TỔNG TIỀN: {self._money_vnd(self.total)}")
        total.setObjectName("PaymentTotal")
        total.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left.addWidget(total)

        method_row = QHBoxLayout()
        self.method_group = QButtonGroup(self)
        methods = [
            ("Tiền mặt", PAYMENT_CASH),
            ("Chuyển khoản", PAYMENT_BANK_TRANSFER),
            ("Thẻ / ví điện tử", PAYMENT_CARD),
        ]
        for label, value in methods:
            button = QPushButton(label)
            button.setObjectName("PaymentMethod")
            button.setCheckable(True)
            button.setChecked(value == self.payment_method)
            button.clicked.connect(lambda _checked=False, method=value: self._set_payment_method(method))
            self.method_group.addButton(button)
            method_row.addWidget(button)
        left.addLayout(method_row)

        qr = self._payment_qr_label()
        left.addWidget(qr, 0, Qt.AlignmentFlag.AlignCenter)
        qr_note = QLabel("Quét mã QR để thanh toán\nSuperPOS - VCB: 1234567890\nThuế (0%) - VCB 1234567890")
        qr_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_note.setWordWrap(True)
        qr_note.setStyleSheet("font-size: 14px; color: #111426;")
        qr_note.setText(self._payment_note_text())
        left.addWidget(qr_note)
        self.auto_confirm_label = QLabel("Đang chờ SePay xác nhận giao dịch...")
        self.auto_confirm_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.auto_confirm_label.setWordWrap(True)
        self.auto_confirm_label.setStyleSheet("font-size: 12px; color: #087d55; font-weight: 800;")
        left.addWidget(self.auto_confirm_label)
        left.addStretch()

        right = self._receipt_preview()
        card_layout.addLayout(left, 2)
        card_layout.addWidget(right, 1)
        root.addWidget(card, 1)

        actions = QHBoxLayout()
        print_button = QPushButton("In hóa đơn")
        print_button.setObjectName("PaymentPrintButton")
        print_button.setText("In phieu tam tinh")
        print_button.clicked.connect(self._create_pending_invoice)
        confirm = QPushButton("Xác nhận thanh toán")
        confirm.setObjectName("PaymentPrimaryButton")
        confirm.clicked.connect(self.accept)
        actions.addWidget(print_button, 1)
        actions.addWidget(confirm, 1)
        root.addLayout(actions)

    def _payment_qr_label(self) -> QLabel:
        label = QLabel()
        label.setFixedSize(240, 240)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("background: #ffffff; border: 1px solid #d8d1e7; border-radius: 10px;")

        pixmap = self._payment_qr_pixmap()
        if pixmap is not None and not pixmap.isNull():
            label.setPixmap(
                pixmap.scaled(
                    label.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            label.setText("QR")
        return label

    def _payment_qr_pixmap(self) -> QPixmap | None:
        png_data = fetch_vietqr_png(
            self.payment_account,
            self.total,
            self.payment_reference,
        )
        if png_data is None:
            png_data = make_qr_png_bytes(
                build_local_qr_payload(
                    self.payment_account,
                    self.total,
                    self.payment_reference,
                )
            )

        pixmap = QPixmap()
        if not pixmap.loadFromData(png_data):
            return None
        return pixmap

    def _payment_note_text(self) -> str:
        return "\n".join(
            [
                "Quét mã QR để chuyển khoản",
                f"Ngân hàng: {self.payment_account.display_bank}",
                f"Số tài khoản: {self.payment_account.account_number}",
                f"Chủ tài khoản: {self.payment_account.account_name}",
                f"Nội dung: {self.payment_reference}",
            ]
        )

    def _check_auto_payment_confirmation(self) -> None:
        if self.payment_method != PAYMENT_BANK_TRANSFER:
            return

        transaction = find_matching_sepay_transaction(self.payment_reference, self.total)
        if transaction is None:
            return

        self.confirmed_by_webhook = True
        if hasattr(self, "auto_confirm_label"):
            self.auto_confirm_label.setText("SePay đã xác nhận giao dịch. Đang hoàn tất hóa đơn...")
        self.accept()

    def _receipt_preview(self) -> QFrame:
        panel = QFrame()
        panel.setStyleSheet("QFrame { background: #ffffff; border: 1px solid #d8d1e7; border-radius: 9px; }")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        title = QLabel("HÓA ĐƠN TẠM TÍNH")
        title.setStyleSheet("font-size: 15px; font-weight: 950;")
        layout.addWidget(title)
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: #d8d1e7;")
        layout.addWidget(line)

        for item in self.cart_items[:6]:
            row = QHBoxLayout()
            name = QLabel(str(get_value(item, "name", "")))
            name.setWordWrap(True)
            value = QLabel(f"- {self._money_vnd(get_value(item, 'subtotal', 0))}")
            value.setAlignment(Qt.AlignmentFlag.AlignRight)
            row.addWidget(name, 1)
            row.addWidget(value)
            layout.addLayout(row)

        layout.addStretch()
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background: #d8d1e7;")
        layout.addWidget(divider)
        subtotal = self.summary.get("subtotal", self.total)
        discount = self.summary.get("discount_amount", 0)
        percent = self.summary.get("discount_percent", 0)
        layout.addWidget(self._receipt_total_row("Tạm tính:", subtotal, False))
        if Decimal(str(discount or 0)) > 0:
            layout.addWidget(self._receipt_total_row(f"Giảm giá ({percent}%):", -Decimal(str(discount)), False))
        layout.addWidget(self._receipt_total_row("Thuế (0%):", Decimal("0"), False))
        layout.addWidget(self._receipt_total_row("Cần thanh toán:", self.total, True))
        return panel

    def _receipt_total_row(self, label_text: str, value: Any, bold: bool) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        label = QLabel(label_text)
        value_label = QLabel(self._money_vnd(value))
        value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        if bold:
            label.setStyleSheet("font-weight: 950;")
            value_label.setStyleSheet("font-weight: 950;")
        layout.addWidget(label)
        layout.addWidget(value_label)
        return row

    def _set_payment_method(self, method: str) -> None:
        self.payment_method = method

    def _create_pending_invoice(self) -> None:
        self.result_action = "pending"
        self.accept()

    def data(self) -> dict[str, Any]:
        return {
            "payment_method": self.payment_method,
            "customer_money": self.total,
            "invoice_code": self.invoice_code,
            "confirmed_by_webhook": self.confirmed_by_webhook,
            "action": self.result_action,
        }

    def _money_vnd(self, value: Any) -> str:
        try:
            amount = Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            amount = Decimal("0")
        return f"{int(amount):,} VND"

    def accept(self) -> None:
        if self.auto_confirm_timer.isActive():
            self.auto_confirm_timer.stop()
        super().accept()

    def reject(self) -> None:
        if self.auto_confirm_timer.isActive():
            self.auto_confirm_timer.stop()
        super().reject()


class QuickCustomerDialog(QDialog):
    def __init__(self, phone: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tạo hội viên nhanh")
        self.setMinimumWidth(360)
        layout = QFormLayout(self)
        self.phone_input = QLineEdit(phone)
        self.name_input = QLineEdit()
        self.email_input = QLineEdit()
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow("Số điện thoại", self.phone_input)
        layout.addRow("Họ tên", self.name_input)
        layout.addRow("Email", self.email_input)
        layout.addWidget(buttons)

    def data(self) -> dict:
        return {
            "phone": self.phone_input.text(),
            "full_name": self.name_input.text(),
            "email": self.email_input.text(),
        }
