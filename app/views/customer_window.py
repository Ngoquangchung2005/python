from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.customer_controller import CustomerController
from app.core.constants import (
    CUSTOMER_STATUS_ACTIVE,
    CUSTOMER_STATUS_INACTIVE,
    RANK_BRONZE,
    RANK_DIAMOND,
    RANK_GOLD,
    RANK_SILVER,
)
from app.views.ui_helpers import add_shadow, apply_app_style, get_value, show_response


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


CUSTOMER_STYLESHEET = """
QWidget#CustomerRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#CustomerTitle {
    color: #0b1022;
    font-size: 28px;
    font-weight: 950;
}
QLabel#CustomerSubtitle {
    color: #373447;
    font-size: 14px;
}
QFrame#CustomerPanel, QFrame#CustomerSideCard {
    background: #ffffff;
    border: 1px solid #f0edf8;
    border-radius: 18px;
}
QFrame#CustomerMetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#CustomerMetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#VipMetricItem {
    background: #f7f2ff;
    border: 1px solid #ddceff;
    border-radius: 14px;
}
QFrame#CustomerMetricDivider {
    background: #ece8f4;
    border: none;
}
QFrame#CustomerFilterPanel {
    background: #fbfaff;
    border: 1px solid #ede8f6;
    border-radius: 16px;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 20px;
    font-weight: 900;
}
QLineEdit#CustomerSearch, QLineEdit#CustomerInput, QComboBox#CustomerFilter {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 14px;
    padding: 11px 14px;
    color: #333143;
    font-size: 14px;
}
QLineEdit#CustomerSearch:focus, QLineEdit#CustomerInput:focus, QComboBox#CustomerFilter:focus {
    border: 1px solid #7d55f0;
}
QComboBox#CustomerFilter {
    padding-right: 30px;
}
QComboBox#CustomerFilter::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border: none;
    border-top-right-radius: 14px;
    border-bottom-right-radius: 14px;
}
QComboBox#CustomerFilter::down-arrow {
    image: none;
    width: 0;
    height: 0;
}
QPushButton#CustomerPrimaryButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 12px 20px;
    font-size: 15px;
    font-weight: 900;
}
QPushButton#CustomerPrimaryButton:hover {
    background: #4f0abd;
}
QPushButton#CustomerOutlineButton {
    background: #ffffff;
    color: #171329;
    border: 1px solid #d2c9e7;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#CustomerDangerButton {
    background: #fff0ed;
    color: #bd3500;
    border: 1px solid #f3c3b7;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#PaginationButton {
    background: #ffffff;
    color: #171329;
    border: 1px solid #d2c9e7;
    border-radius: 12px;
    padding: 0px;
    font-weight: 850;
}
QPushButton#PaginationButton:hover {
    background: #f1ebff;
}
QPushButton#PaginationButton:disabled {
    background: #f8f6ff;
    color: #aaa4ba;
}
QPushButton#PaginationActiveButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 0px;
    font-weight: 950;
}
QPushButton#EditButton {
    background: transparent;
    color: #3d394e;
    border: none;
    border-radius: 15px;
    padding: 0px 14px;
    font-weight: 900;
}
QPushButton#EditButton:hover {
    background: #eee8ff;
    color: #5c0bdc;
}
QTableWidget#CustomerTable {
    background: #ffffff;
    border: 1px solid #e7e2f0;
    border-radius: 14px;
    gridline-color: #e6e1ef;
    selection-background-color: #efe8ff;
    alternate-background-color: #fbfaff;
    color: #101326;
}
QTableWidget#CustomerTable::item {
    padding: 10px 12px;
    border-bottom: 1px solid #f0edf6;
}
QHeaderView::section {
    background: #f4f1ff;
    color: #211d32;
    border: none;
    padding: 13px 10px;
    font-size: 12px;
    font-weight: 850;
}
QFrame#PurchaseCard {
    background: #ffffff;
    border: 1px solid #d7dff3;
    border-radius: 10px;
}
QFrame#LoyaltyCard {
    background: #eef1ff;
    border: none;
    border-radius: 12px;
}
"""


class CustomerFormDialog(QDialog):
    def __init__(self, parent: QWidget, title: str, customer: Any | None = None):
        super().__init__(parent)
        self.customer = customer
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setStyleSheet(CUSTOMER_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(14)

        title_label = QLabel(title)
        title_label.setObjectName("PanelTitle")
        layout.addWidget(title_label)

        self.phone_input = QLineEdit()
        self.phone_input.setObjectName("CustomerInput")
        self.phone_input.setPlaceholderText("Nhập số điện thoại")
        self.name_input = QLineEdit()
        self.name_input.setObjectName("CustomerInput")
        self.name_input.setPlaceholderText("Nhập họ tên hội viên")
        self.email_input = QLineEdit()
        self.email_input.setObjectName("CustomerInput")
        self.email_input.setPlaceholderText("Email tùy chọn")
        self.status_combo = QComboBox()
        self.status_combo.setObjectName("CustomerFilter")
        self.status_combo.addItem("Đang hoạt động", CUSTOMER_STATUS_ACTIVE)
        self.status_combo.addItem("Ngừng hoạt động", CUSTOMER_STATUS_INACTIVE)

        for label_text, widget in [
            ("Số điện thoại *", self.phone_input),
            ("Họ tên *", self.name_input),
            ("Email", self.email_input),
            ("Trạng thái", self.status_combo),
        ]:
            label = QLabel(label_text)
            label.setStyleSheet("font-weight: 850; color: #2f2b40;")
            layout.addWidget(label)
            layout.addWidget(widget)

        if customer is not None:
            self._load_customer(customer)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Hủy")
        cancel.setObjectName("CustomerOutlineButton")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Lưu hội viên")
        save.setObjectName("CustomerPrimaryButton")
        save.clicked.connect(self._accept_if_valid)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def form_data(self) -> dict[str, Any]:
        return {
            "phone": self.phone_input.text().strip(),
            "name": self.name_input.text().strip(),
            "email": self.email_input.text().strip(),
            "status": self.status_combo.currentData(),
        }

    def _load_customer(self, customer: Any) -> None:
        self.phone_input.setText(str(get_value(customer, "phone", "")))
        self.phone_input.setEnabled(False)
        self.name_input.setText(str(get_value(customer, "full_name", "") or ""))
        self.email_input.setText(str(get_value(customer, "email", "") or ""))
        index = self.status_combo.findData(get_value(customer, "status"))
        self.status_combo.setCurrentIndex(max(index, 0))

    def _accept_if_valid(self) -> None:
        data = self.form_data()
        if not data["phone"] or not data["name"]:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập số điện thoại và họ tên.")
            return
        self.accept()


class CustomerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = CustomerController()
        self.customers: list[Any] = []
        self.filtered_customers: list[Any] = []
        self.paged_customers: list[Any] = []
        self.selected_customer = None
        self.selected_id = None
        self.recent_purchases: list[dict[str, Any]] = []
        self.recent_purchases_error = ""
        self.current_page = 1
        self.page_size = 6
        self.metric_value_labels: dict[str, QLabel] = {}
        self.metric_subtitle_labels: dict[str, QLabel] = {}

        self.setWindowTitle("Quản lý hội viên")
        self.resize(1180, 760)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + CUSTOMER_STYLESHEET)
        self._build_ui()
        self.refresh_data()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("CustomerRoot")
        root.setStyleSheet(CUSTOMER_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(22)

        layout.addWidget(self._header())
        layout.addWidget(self._metrics_row())

        layout.addWidget(self._filter_bar())
        layout.addWidget(self._member_table_panel(), 2)
        layout.addWidget(self._recent_purchases_panel(), 1)
        self.setCentralWidget(root)

    def _header(self) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        title = QLabel("Quản lý hội viên")
        title.setObjectName("CustomerTitle")
        subtitle = QLabel("Quản lý hội viên, điểm tích lũy, hạng thành viên và lịch sử chi tiêu.")
        subtitle.setObjectName("CustomerSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        return wrapper

    def _metrics_row(self) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("CustomerMetricStrip")
        wrapper.setMinimumHeight(112)
        wrapper.setMaximumHeight(122)
        wrapper.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        add_shadow(wrapper)

        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(0)
        cards = [
            ("total", "TỔNG HỘI VIÊN", "0", "", "member", "#6f28eb", "#efe5ff", False),
            ("new", "HỘI VIÊN MỚI", "0", "Tháng này", "plus", "#087d55", "#d8fae8", False),
            ("bronze", "HẠNG ĐỒNG", "0", "", "vip", "#b88916", "#fff2d5", False),
            ("silver", "HẠNG BẠC", "0", "", "vip", "#555b67", "#eef0f5", False),
            ("vip", "VÀNG / KIM CƯƠNG", "0 / 0", "", "vip", "#5c0bdc", "#e6e6ff", True),
            ("revenue", "TỔNG DOANH THU", "0", "", "revenue", "#5c0bdc", "#eee8ff", False),
        ]
        for index, (key, title, value, subtitle, icon, accent, fill, vip) in enumerate(cards):
            layout.addWidget(self._metric_item(key, title, value, subtitle, icon, accent, fill, vip), 1)
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("CustomerMetricDivider")
                divider.setFixedWidth(1)
                divider.setFixedHeight(58)
                layout.addWidget(divider, 0, Qt.AlignmentFlag.AlignVCenter)
        return wrapper

    def _metric_item(
        self,
        key: str,
        title: str,
        value: str,
        subtitle: str,
        icon: str,
        accent: str,
        fill: str,
        vip: bool,
    ) -> QFrame:
        item = QFrame()
        item.setObjectName("VipMetricItem" if vip else "CustomerMetricItem")
        item.setMinimumHeight(90)
        item.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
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
        value_label.setStyleSheet(f"font-size: 22px; font-weight: 950; color: {accent if key == 'revenue' else '#0b1022'};")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet(f"font-size: 10px; font-weight: 800; color: {accent};")

        text_box.addWidget(title_label)
        text_box.addWidget(value_label)
        if subtitle:
            text_box.addWidget(subtitle_label)
        else:
            text_box.addStretch()
        layout.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(text_box, 1)
        self.metric_value_labels[key] = value_label
        self.metric_subtitle_labels[key] = subtitle_label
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

    def _filter_bar(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("CustomerFilterPanel")
        add_shadow(panel)
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("CustomerSearch")
        self.search_input.setPlaceholderText("Tìm theo số điện thoại, tên hoặc email...")
        self.search_input.setMinimumHeight(44)
        search_icon = ICON_DIR / "search.svg"
        if search_icon.exists():
            self.search_input.addAction(QIcon(str(search_icon)), QLineEdit.ActionPosition.LeadingPosition)
        self.search_input.textChanged.connect(self.apply_filters)

        self.rank_filter = QComboBox()
        self.rank_filter.setObjectName("CustomerFilter")
        self.rank_filter.addItem("Tất cả hạng", None)
        for rank in [RANK_BRONZE, RANK_SILVER, RANK_GOLD, RANK_DIAMOND]:
            self.rank_filter.addItem(self._rank_text(rank), rank)
        self.rank_filter.setMinimumHeight(44)
        self.rank_filter.setFixedWidth(160)
        self.rank_filter.currentIndexChanged.connect(self.apply_filters)

        self.status_filter = QComboBox()
        self.status_filter.setObjectName("CustomerFilter")
        self.status_filter.addItem("Tất cả trạng thái", None)
        self.status_filter.addItem("Đang hoạt động", CUSTOMER_STATUS_ACTIVE)
        self.status_filter.addItem("Ngừng hoạt động", CUSTOMER_STATUS_INACTIVE)
        self.status_filter.setMinimumHeight(44)
        self.status_filter.setFixedWidth(170)
        self.status_filter.currentIndexChanged.connect(self.apply_filters)

        refresh = QPushButton("Làm mới")
        refresh.setObjectName("CustomerOutlineButton")
        refresh.setMinimumHeight(44)
        refresh.setFixedWidth(116)
        refresh.clicked.connect(self.refresh_data)
        add = QPushButton("Thêm hội viên")
        add.setObjectName("CustomerPrimaryButton")
        add.setIcon(self._make_icon("plus", "#ffffff", 16))
        add.setIconSize(QSize(16, 16))
        add.setMinimumHeight(44)
        add.setFixedWidth(166)
        add.clicked.connect(self.open_create_dialog)
        layout.addWidget(self.search_input, 2)
        layout.addWidget(self.rank_filter, 1)
        layout.addWidget(self.status_filter, 1)
        layout.addWidget(refresh)
        layout.addWidget(add)
        return panel

    def _member_table_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("CustomerPanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.table = QTableWidget()
        self.table.setObjectName("CustomerTable")
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            ["MÃ", "HỘI VIÊN", "LIÊN HỆ", "ĐIỂM", "HẠNG", "ĐÃ CHI", "TRẠNG THÁI", "THAO TÁC"]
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
        for column, width in {0: 80, 2: 140, 3: 90, 4: 130, 5: 130, 6: 140, 7: 110}.items():
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setMinimumHeight(520)
        layout.addWidget(self.table, 1)

        footer = QWidget()
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(20, 14, 20, 14)
        self.entries_label = QLabel("Hiển thị 0 hội viên")
        self.entries_label.setStyleSheet("color: #302d40;")
        footer_layout.addWidget(self.entries_label)
        footer_layout.addStretch()
        self.pagination_layout = QHBoxLayout()
        self.pagination_layout.setContentsMargins(0, 0, 0, 0)
        self.pagination_layout.setSpacing(8)
        footer_layout.addLayout(self.pagination_layout)
        layout.addWidget(footer)
        return panel

    def _recent_purchases_panel(self) -> QFrame:
        self.purchase_panel = QFrame()
        self.purchase_panel.setObjectName("CustomerPanel")
        add_shadow(self.purchase_panel)
        self.purchase_layout = QVBoxLayout(self.purchase_panel)
        self.purchase_layout.setContentsMargins(24, 22, 24, 22)
        self.purchase_layout.setSpacing(16)
        self._refresh_recent_purchases()
        return self.purchase_panel

    def _member_detail_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("CustomerSideCard")
        panel.setFixedWidth(360)
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(14)

        title = QLabel("Thông tin hội viên")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        self.phone_input = QLineEdit()
        self.phone_input.setObjectName("CustomerInput")
        self.name_input = QLineEdit()
        self.name_input.setObjectName("CustomerInput")
        self.email_input = QLineEdit()
        self.email_input.setObjectName("CustomerInput")
        self.status_combo = QComboBox()
        self.status_combo.setObjectName("CustomerFilter")
        self.status_combo.addItem("Đang hoạt động", CUSTOMER_STATUS_ACTIVE)
        self.status_combo.addItem("Ngừng hoạt động", CUSTOMER_STATUS_INACTIVE)

        for label, widget in [
            ("Số điện thoại", self.phone_input),
            ("Họ tên", self.name_input),
            ("Email", self.email_input),
            ("Trạng thái", self.status_combo),
        ]:
            text = QLabel(label)
            text.setStyleSheet("font-weight: 850; color: #2f2b40;")
            layout.addWidget(text)
            layout.addWidget(widget)

        loyalty = QFrame()
        loyalty.setObjectName("LoyaltyCard")
        loyalty_layout = QVBoxLayout(loyalty)
        loyalty_layout.setContentsMargins(18, 16, 18, 16)
        self.current_points_label = QLabel("Điểm hiện tại\n0")
        self.current_points_label.setStyleSheet("font-size: 14px; font-weight: 850; color: #5c0bdc;")
        self.total_spent_label = QLabel("Tổng chi tiêu\n0")
        self.total_spent_label.setStyleSheet("font-size: 14px; font-weight: 850; color: #111426;")
        loyalty_layout.addWidget(self.current_points_label)
        loyalty_layout.addWidget(self.total_spent_label)
        layout.addWidget(loyalty)

        save = QPushButton("Lưu hội viên")
        save.setObjectName("CustomerPrimaryButton")
        save.clicked.connect(self.save_customer)
        deactivate = QPushButton("Ngừng hoạt động")
        deactivate.setObjectName("CustomerDangerButton")
        deactivate.clicked.connect(self.deactivate_customer)
        layout.addWidget(save)
        layout.addWidget(deactivate)
        layout.addStretch()
        return panel

    def refresh_data(self) -> None:
        response = self.controller.get_all()
        if not show_response(self, response):
            return
        self.customers = response.data or []
        self.apply_filters()
        self._refresh_stats()
        self._load_recent_purchases()
        self._refresh_recent_purchases()

    def apply_filters(self) -> None:
        keyword = self.search_input.text().strip().casefold() if hasattr(self, "search_input") else ""
        rank = self.rank_filter.currentData() if hasattr(self, "rank_filter") else None
        status = self.status_filter.currentData() if hasattr(self, "status_filter") else None
        rows = []
        for customer in self.customers:
            haystack = " ".join(
                [
                    str(get_value(customer, "phone", "")),
                    str(get_value(customer, "full_name", "")),
                    str(get_value(customer, "email", "")),
                ]
            ).casefold()
            if keyword and keyword not in haystack:
                continue
            if rank is not None and get_value(customer, "rank_level") != rank:
                continue
            if status is not None and get_value(customer, "status") != status:
                continue
            rows.append(customer)
        self.filtered_customers = rows
        self.current_page = 1
        self._refresh_customer_page()

    def open_create_dialog(self) -> None:
        dialog = CustomerFormDialog(self, "Thêm hội viên")
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        data = dialog.form_data()
        response = self.controller.create(data["phone"], data["name"], data["email"])
        if show_response(self, response):
            self.refresh_data()

    def edit_customer(self, customer) -> None:
        customer_id = get_value(customer, "id")
        if customer_id is None:
            return
        dialog = CustomerFormDialog(self, "Chỉnh sửa hội viên", customer)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        data = dialog.form_data()
        response = self.controller.update(
            int(customer_id),
            data["name"],
            data["email"],
            data["status"],
        )
        if show_response(self, response):
            self.refresh_data()

    def save_customer(self) -> None:
        if not hasattr(self, "phone_input"):
            return
        if self.selected_id is None:
            response = self.controller.create(
                self.phone_input.text(),
                self.name_input.text(),
                self.email_input.text(),
            )
        else:
            response = self.controller.update(
                self.selected_id,
                self.name_input.text(),
                self.email_input.text(),
                self.status_combo.currentData(),
            )
        if show_response(self, response):
            self.clear_form()
            self.refresh_data()

    def deactivate_customer(self) -> None:
        if self.selected_id is None:
            return
        response = self.controller.deactivate(self.selected_id)
        if show_response(self, response):
            self.clear_form()
            self.refresh_data()

    def clear_form(self) -> None:
        self.selected_id = None
        self.selected_customer = None
        if not hasattr(self, "phone_input"):
            if hasattr(self, "table"):
                self.table.clearSelection()
            return
        self.phone_input.setEnabled(True)
        self.phone_input.clear()
        self.name_input.clear()
        self.email_input.clear()
        self.status_combo.setCurrentIndex(0)
        self.current_points_label.setText("Điểm hiện tại\n0")
        self.total_spent_label.setText("Tổng chi tiêu\n0")
        self.table.clearSelection()
        self.phone_input.setFocus()

    def select_row(self, row: int, _column: int) -> None:
        if row < 0 or row >= len(self.paged_customers):
            return
        self.selected_customer = self.paged_customers[row]
        self.selected_id = get_value(self.selected_customer, "id")

    def _select_customer(self, customer) -> None:
        self.selected_customer = customer
        self.selected_id = get_value(customer, "id")
        if not hasattr(self, "phone_input"):
            return
        self.phone_input.setText(str(get_value(customer, "phone", "")))
        self.phone_input.setEnabled(False)
        self.name_input.setText(str(get_value(customer, "full_name", "") or ""))
        self.email_input.setText(str(get_value(customer, "email", "") or ""))
        index = self.status_combo.findData(get_value(customer, "status"))
        self.status_combo.setCurrentIndex(max(index, 0))
        self.current_points_label.setText(f"Điểm hiện tại\n{self._format_count(get_value(customer, 'points', 0))}")
        self.total_spent_label.setText(
            f"Tổng chi tiêu\n{self._money_short(get_value(customer, 'total_spent', 0))}"
        )

    def _fill_table(self) -> None:
        self.table.setRowCount(len(self.paged_customers))
        for row_index, customer in enumerate(self.paged_customers):
            values = [
                f"{int(get_value(customer, 'id') or row_index + 1):02d}",
                str(get_value(customer, "full_name", "") or "Khách lẻ"),
                str(get_value(customer, "phone", "")),
                str(get_value(customer, "points", 0)),
                "",
                self._money_short(get_value(customer, "total_spent", 0)),
                "",
                "",
            ]
            for column, value in enumerate(values):
                if column == 4:
                    self.table.setCellWidget(row_index, column, self._rank_badge(get_value(customer, "rank_level")))
                elif column == 6:
                    self.table.setCellWidget(row_index, column, self._status_badge(get_value(customer, "status")))
                elif column == 7:
                    self.table.setCellWidget(row_index, column, self._actions_cell(customer))
                else:
                    self._set_item(row_index, column, value, column == 3)
            self.table.setRowHeight(row_index, 72)

    def _set_item(self, row: int, column: int, value: str, accent: bool = False) -> None:
        item = QTableWidgetItem(value)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        if accent:
            item.setForeground(QColor("#5c0bdc"))
        self.table.setItem(row, column, item)

    def _rank_badge(self, rank: str) -> QWidget:
        styles = {
            RANK_BRONZE: ("Đồng", "#a94608", "#ffe6d3", "#f4b37b"),
            RANK_SILVER: ("Bạc", "#555b67", "#eef0f5", "#d0d4dd"),
            RANK_GOLD: ("Vàng", "#9b6d00", "#fff3c9", "#f0d26b"),
            RANK_DIAMOND: ("Kim cương", "#145ac5", "#ddecff", "#9cc5ff"),
        }
        text, color, bg, border = styles.get(rank, (self._rank_text(rank), "#555b67", "#eef0f5", "#d0d4dd"))
        return self._pill(text, color, bg, border)

    def _status_badge(self, status: str) -> QWidget:
        if status == CUSTOMER_STATUS_ACTIVE:
            return self._pill("Hoạt động", "#087d55", "#d8fae8", "#d8fae8")
        return self._pill("Tạm ngừng", "#77768c", "#eceeff", "#eceeff")

    def _pill(self, text: str, color: str, bg: str, border: str) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel(text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedHeight(30)
        badge.setMinimumWidth(92)
        badge.setStyleSheet(
            f"background: {bg}; color: {color}; border: 1px solid {border}; "
            "border-radius: 15px; padding: 0px 14px; font-size: 12px; font-weight: 850;"
        )
        layout.addWidget(badge)
        return wrapper

    def _actions_cell(self, customer) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button = QPushButton("Sửa")
        button.setObjectName("EditButton")
        button.setFixedSize(76, 34)
        button.clicked.connect(lambda _checked=False, item=customer: self.edit_customer(item))
        layout.addWidget(button)
        return wrapper

    def _refresh_stats(self) -> None:
        total = len(self.customers)
        active_customers = [c for c in self.customers if get_value(c, "status") == CUSTOMER_STATUS_ACTIVE]
        new_members = self._new_members_this_month(active_customers)
        bronze = sum(1 for c in active_customers if get_value(c, "rank_level") == RANK_BRONZE)
        silver = sum(1 for c in active_customers if get_value(c, "rank_level") == RANK_SILVER)
        gold = sum(1 for c in active_customers if get_value(c, "rank_level") == RANK_GOLD)
        diamond = sum(1 for c in active_customers if get_value(c, "rank_level") == RANK_DIAMOND)
        revenue = sum((self._to_decimal(get_value(c, "total_spent", 0)) for c in self.customers), Decimal("0"))

        self.metric_value_labels["total"].setText(self._format_count(total))
        self.metric_value_labels["new"].setText(str(new_members))
        self.metric_value_labels["bronze"].setText(str(bronze))
        self.metric_value_labels["silver"].setText(str(silver))
        self.metric_value_labels["vip"].setText(f"{gold} / {diamond}")
        self.metric_value_labels["revenue"].setText(self._money_compact(revenue))

    def _load_recent_purchases(self) -> None:
        response = self.controller.get_recent_purchases(3)
        if response.success:
            self.recent_purchases = response.data or []
            self.recent_purchases_error = ""
            return

        self.recent_purchases = []
        self.recent_purchases_error = response.message or "Không tải được chi tiêu hội viên gần đây"

    def _refresh_recent_purchases(self) -> None:
        if not hasattr(self, "purchase_layout"):
            return
        while self.purchase_layout.count():
            item = self.purchase_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        title = QLabel("Chi tiêu hội viên gần đây")
        title.setObjectName("PanelTitle")
        self.purchase_layout.addWidget(title)

        if self.recent_purchases_error:
            message = QLabel(self.recent_purchases_error)
            message.setWordWrap(True)
            message.setStyleSheet("color: #bd2446;")
            self.purchase_layout.addWidget(message)
            return

        if not self.recent_purchases:
            empty = QLabel("Chưa có hóa đơn hội viên gần đây")
            empty.setStyleSheet("color: #6d6878;")
            self.purchase_layout.addWidget(empty)
            return

        row = QHBoxLayout()
        row.setSpacing(18)
        for purchase in self.recent_purchases:
            row.addWidget(self._purchase_card(purchase), 1)
        row.addStretch()
        self.purchase_layout.addLayout(row)

    def _purchase_card(self, purchase: dict[str, Any]) -> QFrame:
        card = QFrame()
        card.setObjectName("PurchaseCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        code_row = QHBoxLayout()
        code = QLabel(str(get_value(purchase, "invoice_code", "-")))
        code.setStyleSheet("font-weight: 850;")
        time = QLabel(self._date_time_text(get_value(purchase, "created_at")))
        time.setStyleSheet("color: #4d485e;")
        code_row.addWidget(code)
        code_row.addStretch()
        code_row.addWidget(time)
        name = QLabel(str(get_value(purchase, "customer_name", "") or "Hội viên"))
        phone = str(get_value(purchase, "customer_phone", "") or "").strip()
        if phone:
            name.setToolTip(phone)
        amount = QLabel(self._money_short(get_value(purchase, "total_amount", 0)))
        amount.setStyleSheet("font-size: 20px; font-weight: 950; color: #080b1d;")
        points = QLabel(f"+{int(get_value(purchase, 'earned_points', 0) or 0)} điểm")
        points.setAlignment(Qt.AlignmentFlag.AlignCenter)
        points.setStyleSheet("background: #e8fbef; color: #009241; border-radius: 12px; padding: 5px 10px;")
        bottom = QHBoxLayout()
        bottom.addWidget(amount)
        bottom.addStretch()
        bottom.addWidget(points)
        layout.addLayout(code_row)
        layout.addWidget(name)
        layout.addLayout(bottom)
        return card

    def _refresh_entries(self) -> None:
        total = len(self.filtered_customers)
        shown = len(self.paged_customers)
        if not shown:
            self.entries_label.setText("Không có hội viên phù hợp")
            return

        start = (self.current_page - 1) * self.page_size + 1
        end = start + shown - 1
        self.entries_label.setText(
            f"Hiển thị {start}-{end} / {self._format_count(total)} hội viên"
        )

    def _refresh_customer_page(self) -> None:
        total_pages = self._total_pages()
        self.current_page = min(max(self.current_page, 1), total_pages)
        start = (self.current_page - 1) * self.page_size
        end = start + self.page_size
        self.paged_customers = self.filtered_customers[start:end]
        self._fill_table()
        self._refresh_entries()
        self._refresh_pagination()

    def _refresh_pagination(self) -> None:
        if not hasattr(self, "pagination_layout"):
            return
        while self.pagination_layout.count():
            item = self.pagination_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        total_pages = self._total_pages()
        previous_button = self._pagination_button("<", self.current_page - 1)
        previous_button.setEnabled(self.current_page > 1 and bool(self.filtered_customers))
        self.pagination_layout.addWidget(previous_button)

        for page in self._visible_pages(total_pages):
            button = self._pagination_button(str(page), page, page == self.current_page)
            button.setEnabled(bool(self.filtered_customers))
            self.pagination_layout.addWidget(button)

        next_button = self._pagination_button(">", self.current_page + 1)
        next_button.setEnabled(self.current_page < total_pages and bool(self.filtered_customers))
        self.pagination_layout.addWidget(next_button)

    def _pagination_button(self, text: str, page: int, active: bool = False) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("PaginationActiveButton" if active else "PaginationButton")
        button.setFixedSize(40, 36)
        button.clicked.connect(lambda _checked=False, target=page: self._go_to_page(target))
        return button

    def _go_to_page(self, page: int) -> None:
        total_pages = self._total_pages()
        target = min(max(page, 1), total_pages)
        if target == self.current_page:
            return
        self.current_page = target
        self._refresh_customer_page()

    def _total_pages(self) -> int:
        if not self.filtered_customers:
            return 1
        return max(1, (len(self.filtered_customers) + self.page_size - 1) // self.page_size)

    def _visible_pages(self, total_pages: int) -> list[int]:
        if total_pages <= 5:
            return list(range(1, total_pages + 1))
        start = max(1, self.current_page - 2)
        end = min(total_pages, start + 4)
        start = max(1, end - 4)
        return list(range(start, end + 1))

    def _new_members_this_month(self, customers: list[Any]) -> int:
        today = __import__("datetime").date.today()
        count = 0
        for customer in customers:
            created_at = get_value(customer, "created_at")
            if hasattr(created_at, "year") and created_at.year == today.year and created_at.month == today.month:
                count += 1
        return count

    def _date_time_text(self, value: Any) -> str:
        if hasattr(value, "strftime"):
            return value.strftime("%H:%M - %d/%m/%Y")
        return str(value or "-")

    def _format_count(self, value: Any) -> str:
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return "0"

    def _money_short(self, value: Any) -> str:
        amount = self._to_decimal(value)
        if amount >= Decimal("1000000"):
            return f"{float(amount / Decimal('1000000')):.1f}M đ"
        if amount >= Decimal("1000"):
            return f"{float(amount / Decimal('1000')):.0f}k đ"
        return f"{int(amount)} đ"

    def _money_compact(self, value: Any) -> str:
        amount = self._to_decimal(value)
        if amount >= Decimal("1000000"):
            return f"{float(amount / Decimal('1000000')):.1f}M"
        if amount >= Decimal("1000"):
            return f"{float(amount / Decimal('1000')):.0f}k"
        return str(int(amount))

    def _rank_text(self, rank: str) -> str:
        return {
            RANK_BRONZE: "Đồng",
            RANK_SILVER: "Bạc",
            RANK_GOLD: "Vàng",
            RANK_DIAMOND: "Kim cương",
        }.get(rank, str(rank).title())

    def _to_decimal(self, value: Any) -> Decimal:
        try:
            return Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0")
