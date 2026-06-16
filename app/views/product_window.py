from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.category_controller import CategoryController
from app.controllers.product_controller import ProductController
from app.core.constants import PRODUCT_STATUS_ACTIVE, PRODUCT_STATUS_INACTIVE
from app.views.ui_helpers import (
    add_shadow,
    apply_app_style,
    get_value,
    show_error,
    show_response,
)
from app.views.scanner_dialog import scan_code_with_dialog


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


PRODUCT_STYLESHEET = """
QWidget#ProductRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#ProductTitle {
    color: #0b1022;
    font-size: 32px;
    font-weight: 900;
}
QLabel#ProductSubtitle {
    color: #373447;
    font-size: 14px;
}
QFrame#ProductPanel {
    background: #ffffff;
    border: 1px solid #ece7f8;
    border-radius: 18px;
}
QFrame#ProductMetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#ProductMetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#ProductAlertMetricItem {
    background: #fff7f6;
    border: 1px solid #ffd9d4;
    border-radius: 14px;
}
QFrame#ProductMetricDivider {
    background: #ece8f4;
    border: none;
}
QFrame#ProductFilterPanel {
    background: #fbfaff;
    border: 1px solid #ede8f6;
    border-radius: 16px;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 20px;
    font-weight: 850;
}
QLineEdit#ProductSearch, QComboBox#ProductFilter {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 14px;
    padding: 11px 14px;
    color: #333143;
    font-size: 14px;
}
QLineEdit#ProductSearch:focus, QComboBox#ProductFilter:focus {
    border: 1px solid #7d55f0;
    background: #ffffff;
}
QComboBox#ProductFilter {
    padding-right: 30px;
}
QComboBox#ProductFilter::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border: none;
    border-top-right-radius: 14px;
    border-bottom-right-radius: 14px;
}
QComboBox#ProductFilter::down-arrow {
    image: none;
    width: 0;
    height: 0;
}
QPushButton#ProductPrimaryButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#ProductPrimaryButton:hover {
    background: #4f0abd;
}
QPushButton#ProductOutlineButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #5c0bdc;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#ProductOutlineButton:hover {
    background: #f1ebff;
}
QPushButton#RowActionButton {
    background: #f1ecff;
    color: #5c0bdc;
    border: none;
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 700;
}
QPushButton#RowDangerButton {
    background: #fff0ed;
    color: #bf3600;
    border: none;
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 700;
}
QTableWidget#ProductTable {
    background: #ffffff;
    border: none;
    gridline-color: #e6e1ef;
    selection-background-color: #efe8ff;
    alternate-background-color: #fbf9ff;
    color: #101326;
}
QTableWidget#ProductTable::item {
    padding: 10px;
}
QHeaderView::section {
    background: #f0edf8;
    color: #211d32;
    border: none;
    padding: 13px 10px;
    font-size: 12px;
    font-weight: 800;
}
QDialog {
    background: #f7f5ff;
}
QDialog QLineEdit, QDialog QComboBox, QDialog QSpinBox, QDialog QDoubleSpinBox {
    background: #ffffff;
    border: 1px solid #cfc6eb;
    border-radius: 9px;
    padding: 8px 11px;
    color: #302d40;
    min-height: 24px;
}
QDialog QLabel {
    color: #171528;
    font-weight: 650;
}
QDialogButtonBox QPushButton {
    min-width: 92px;
}
"""


class ProductWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = ProductController()
        self.category_controller = CategoryController()
        self.products: list[Any] = []
        self.filtered_products: list[Any] = []
        self.categories: list[Any] = []
        self.category_names: dict[int, str] = {}
        self.selected_product = None
        self.metric_value_labels: dict[str, QLabel] = {}
        self.metric_subtitle_labels: dict[str, QLabel] = {}

        self.setWindowTitle("Quản lý sản phẩm")
        self.resize(1180, 760)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + PRODUCT_STYLESHEET)
        self._build_ui()
        self.load_categories()
        self.refresh_data()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("ProductRoot")
        root.setStyleSheet(PRODUCT_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)

        layout.addWidget(self._header())
        layout.addWidget(self._metrics_row())
        layout.addWidget(self._filter_bar())

        layout.addWidget(self._product_list_panel(), 1)
        self.setCentralWidget(root)

    def _header(self) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        title = QLabel("Quản lý sản phẩm")
        title.setObjectName("ProductTitle")
        subtitle = QLabel("Quản lý thông tin sản phẩm, giá bán, tồn kho và trạng thái kinh doanh.")
        subtitle.setObjectName("ProductSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        return wrapper

    def _metrics_row(self) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("ProductMetricStrip")
        wrapper.setMinimumHeight(112)
        wrapper.setMaximumHeight(122)
        wrapper.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        add_shadow(wrapper)

        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(0)

        cards = [
            ("total", "TỔNG SẢN PHẨM", "0", "+0 tuần này", "product", "#6f28eb", "#efe5ff", False),
            ("active", "SẢN PHẨM ĐANG BÁN", "0", "0% tồn kho", "inventory", "#139b6a", "#dbfaea", False),
            ("inactive", "NGỪNG KINH DOANH", "0", "Tạm ẩn", "scan", "#555b85", "#e5e9ff", False),
            ("low", "SẮP HẾT HÀNG", "0", "Cần nhập thêm", "alert", "#bd4300", "#fff0e9", True),
        ]
        for index, (key, title, value, subtitle, icon, accent, fill, alert) in enumerate(cards):
            layout.addWidget(
                self._metric_item(key, title, value, subtitle, icon, accent, fill, alert),
                1,
            )
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("ProductMetricDivider")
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
        alert: bool,
    ) -> QFrame:
        item = QFrame()
        item.setObjectName("ProductAlertMetricItem" if alert else "ProductMetricItem")
        item.setMinimumHeight(90)
        item.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(item)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(11)

        icon_label = QLabel()
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFixedSize(34, 34)
        icon_label.setStyleSheet(
            f"background: {fill}; color: {accent}; border-radius: 17px; font-weight: 900;"
        )
        metric_icon = self._make_icon(icon, accent, 17)
        if metric_icon.isNull():
            icon_label.setText(icon.strip()[:2].upper())
        else:
            icon_label.setPixmap(metric_icon.pixmap(QSize(17, 17)))
        layout.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignVCenter)

        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(5)
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #5f596f; font-size: 10px; font-weight: 850;")
        value_label = QLabel(value)
        value_label.setStyleSheet(
            f"color: {'#c81919' if alert else '#0b1022'}; font-size: 22px; font-weight: 950;"
        )
        subtitle_label = QLabel(subtitle)
        subtitle_label.setWordWrap(False)
        subtitle_label.setStyleSheet(
            f"color: {'#bd4300' if alert else accent}; font-size: 10px; font-weight: 800;"
        )
        text_box.addWidget(title_label)
        text_box.addWidget(value_label)
        if subtitle:
            text_box.addWidget(subtitle_label)
        else:
            text_box.addStretch()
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
        panel.setObjectName("ProductFilterPanel")
        panel.setMinimumHeight(72)
        add_shadow(panel)
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("ProductSearch")
        self.search_input.setPlaceholderText("Tìm theo tên, mã sản phẩm hoặc danh mục...")
        self.search_input.setMinimumHeight(44)
        search_icon = ICON_DIR / "search.svg"
        if search_icon.exists():
            self.search_input.addAction(
                QIcon(str(search_icon)),
                QLineEdit.ActionPosition.LeadingPosition,
            )
        self.search_input.textChanged.connect(self.apply_filters)

        self.category_filter = QComboBox()
        self.category_filter.setObjectName("ProductFilter")
        self.category_filter.setMinimumHeight(44)
        self.category_filter.setFixedWidth(210)
        self.category_filter.currentIndexChanged.connect(self.apply_filters)

        self.status_filter = QComboBox()
        self.status_filter.setObjectName("ProductFilter")
        self.status_filter.addItem("Tất cả trạng thái", None)
        self.status_filter.addItem("Đang bán", PRODUCT_STATUS_ACTIVE)
        self.status_filter.addItem("Ngừng bán", PRODUCT_STATUS_INACTIVE)
        self.status_filter.addItem("Sắp hết hàng", "low_stock")
        self.status_filter.setMinimumHeight(44)
        self.status_filter.setFixedWidth(200)
        self.status_filter.currentIndexChanged.connect(self.apply_filters)

        scan_button = QPushButton("Quét Barcode / QR")
        scan_button.setObjectName("ProductOutlineButton")
        scan_button.setMinimumHeight(44)
        scan_button.setFixedWidth(164)
        scan_button.clicked.connect(self.scan_code)

        add_button = QPushButton("+  Thêm sản phẩm")
        add_button.setObjectName("ProductPrimaryButton")
        add_button.setMinimumHeight(44)
        add_button.setFixedWidth(164)
        add_button.clicked.connect(self.open_create_dialog)

        layout.addWidget(self.search_input, 2)
        layout.addWidget(self.category_filter, 1)
        layout.addWidget(self.status_filter, 1)
        layout.addWidget(scan_button)
        layout.addWidget(add_button)
        return panel

    def _product_list_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("ProductPanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 18)
        layout.setSpacing(0)

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 22, 24, 22)
        title = QLabel("Danh sách sản phẩm")
        title.setObjectName("PanelTitle")
        refresh = QPushButton("Lọc")
        refresh.setObjectName("RowActionButton")
        refresh.clicked.connect(self.apply_filters)
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(refresh)
        layout.addWidget(header)

        self.table = QTableWidget()
        self.table.setObjectName("ProductTable")
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            ["ẢNH", "MÃ SP", "TÊN SẢN PHẨM", "DANH MỤC", "GIÁ BÁN", "TỒN", "TRẠNG THÁI", "THAO TÁC"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setWordWrap(False)
        self.table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.table.cellClicked.connect(self.select_row)
        header_view = self.table.horizontalHeader()
        header_view.setStretchLastSection(False)
        for column, width in {
            0: 92,
            1: 120,
            3: 170,
            4: 130,
            5: 86,
            6: 150,
            7: 150,
        }.items():
            header_view.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setMinimumHeight(560)
        layout.addWidget(self.table, 1)

        footer = QWidget()
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(20, 16, 20, 0)
        self.entries_label = QLabel("Hiển thị 0 sản phẩm")
        self.entries_label.setStyleSheet("color: #302d40; font-size: 14px;")
        footer_layout.addWidget(self.entries_label)
        footer_layout.addStretch()
        for text in ["<", "1", "2", "3", ">"]:
            button = QPushButton(text)
            button.setObjectName("RowActionButton")
            button.setFixedSize(36, 36)
            footer_layout.addWidget(button)
        layout.addWidget(footer)
        return panel

    def load_categories(self) -> None:
        response = self.category_controller.get_all()
        if not response.success:
            show_error(self, response.message)
            self.categories = []
            self.category_names = {}
            return

        self.categories = response.data or []
        self.category_names = {
            int(get_value(category, "id")): str(get_value(category, "name"))
            for category in self.categories
            if get_value(category, "id") is not None
        }
        self.category_filter.blockSignals(True)
        self.category_filter.clear()
        self.category_filter.addItem("Tất cả danh mục", None)
        for category in self.categories:
            self.category_filter.addItem(str(get_value(category, "name")), get_value(category, "id"))
        self.category_filter.blockSignals(False)

    def refresh_data(self) -> None:
        response = self.controller.get_all()
        if not response.success:
            show_error(self, response.message)
            return
        self.products = response.data or []
        self.apply_filters()
        self._refresh_metrics()

    def apply_filters(self) -> None:
        keyword = self.search_input.text().strip().lower() if hasattr(self, "search_input") else ""
        category_id = self.category_filter.currentData() if hasattr(self, "category_filter") else None
        status = self.status_filter.currentData() if hasattr(self, "status_filter") else None

        filtered = []
        for product in self.products:
            product_category = self._category_name(product)
            haystack = " ".join(
                [
                    str(get_value(product, "product_code", "")),
                    str(get_value(product, "name", "")),
                    product_category,
                ]
            ).lower()
            if keyword and keyword not in haystack:
                continue
            if category_id is not None and get_value(product, "category_id") != category_id:
                continue
            if status == "low_stock":
                if not self._is_low_stock(product):
                    continue
            elif status is not None and get_value(product, "status") != status:
                continue
            filtered.append(product)

        self.filtered_products = filtered
        self._fill_table()
        self._refresh_entries_label()

    def open_create_dialog(self) -> None:
        dialog = ProductEditorDialog(self.categories, parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        response = self.controller.create(dialog.data())
        if show_response(self, response):
            self.refresh_data()

    def edit_product(self, product) -> None:
        dialog = ProductEditorDialog(self.categories, product, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        product_id = get_value(product, "id")
        response = self.controller.update(product_id, dialog.data())
        if show_response(self, response):
            self.refresh_data()

    def deactivate_product(self, product) -> None:
        product_id = get_value(product, "id")
        if product_id is None:
            return
        response = self.controller.deactivate(product_id)
        if show_response(self, response):
            self.refresh_data()

    def activate_product(self, product) -> None:
        product_id = get_value(product, "id")
        if product_id is None:
            return
        response = self.controller.activate(product_id)
        if show_response(self, response):
            self.refresh_data()

    def scan_code(self) -> None:
        code = scan_code_with_dialog(self, expected_codes=self._known_product_codes())
        if not code:
            return
        self.search_input.setText(str(code))
        self.apply_filters()

    def _known_product_codes(self) -> set[str]:
        return {
            str(get_value(product, "product_code", "")).strip()
            for product in self.products
            if str(get_value(product, "product_code", "")).strip()
        }

    def select_row(self, row: int, _column: int) -> None:
        if row < 0 or row >= len(self.filtered_products):
            return
        self.selected_product = self.filtered_products[row]

    def _fill_table(self) -> None:
        self.table.setRowCount(len(self.filtered_products))
        for row_index, product in enumerate(self.filtered_products):
            self.table.setCellWidget(row_index, 0, self._image_cell(product))

            values = [
                get_value(product, "product_code"),
                get_value(product, "name"),
                self._category_name(product),
                self._format_price(get_value(product, "price", 0)),
                get_value(product, "quantity", 0),
            ]
            for offset, value in enumerate(values, start=1):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if get_value(product, "status") == PRODUCT_STATUS_INACTIVE:
                    item.setForeground(QColor("#898596"))
                    font = QFont()
                    font.setStrikeOut(offset == 2)
                    item.setFont(font)
                if offset == 5 and int(get_value(product, "quantity", 0) or 0) <= 0:
                    item.setForeground(QColor("#bd3500"))
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row_index, offset, item)

            self.table.setCellWidget(row_index, 6, self._status_badge(product))
            self.table.setCellWidget(row_index, 7, self._actions_cell(product))
            self.table.setRowHeight(row_index, 74)

        if self.filtered_products:
            if self.selected_product not in self.filtered_products:
                self.selected_product = self.filtered_products[0]
        elif not self.filtered_products:
            self.selected_product = None

    def _image_cell(self, product) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        image = QLabel()
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image.setFixedSize(58, 58)
        image_path = get_value(product, "image")
        if image_path and Path(str(image_path)).exists():
            pixmap = QPixmap(str(image_path))
            if not pixmap.isNull():
                image.setPixmap(
                    pixmap.scaled(
                        58,
                        58,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
                layout.addWidget(image)
                return wrapper

        image.setText("ẢNH")
        disabled = get_value(product, "status") == PRODUCT_STATUS_INACTIVE
        bg = "#eeeeee" if disabled else "#dfe6ff"
        color = "#a5a3aa" if disabled else "#747083"
        image.setStyleSheet(
            f"background: {bg}; color: {color}; border-radius: 8px; font-size: 11px; font-weight: 800;"
        )
        layout.addWidget(image)
        return wrapper

    def _status_badge(self, product) -> QWidget:
        text, color, bg = self._status_style(product)
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel(text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedHeight(30)
        badge.setMinimumWidth(98)
        badge.setStyleSheet(
            f"background: {bg}; color: {color}; border: 1px solid {bg}; "
            "border-radius: 15px; padding: 0px 14px; font-size: 12px; font-weight: 850;"
        )
        layout.addWidget(badge)
        return wrapper

    def _actions_cell(self, product) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        edit = QPushButton("Sửa")
        edit.setObjectName("RowActionButton")
        edit.setFixedSize(58, 34)
        edit.clicked.connect(lambda _checked=False, item=product: self.edit_product(item))
        is_inactive = get_value(product, "status") == PRODUCT_STATUS_INACTIVE
        disable = QPushButton("Hiển thị" if is_inactive else "Ẩn")
        disable.setObjectName("RowActionButton" if is_inactive else "RowDangerButton")
        disable.setFixedSize(82 if is_inactive else 58, 34)
        if is_inactive:
            disable.clicked.connect(lambda _checked=False, item=product: self.activate_product(item))
        else:
            disable.clicked.connect(lambda _checked=False, item=product: self.deactivate_product(item))

        layout.addWidget(edit)
        layout.addWidget(disable)
        return wrapper

    def _refresh_metrics(self) -> None:
        total = len(self.products)
        active = sum(1 for product in self.products if get_value(product, "status") == PRODUCT_STATUS_ACTIVE)
        inactive = sum(1 for product in self.products if get_value(product, "status") == PRODUCT_STATUS_INACTIVE)
        low = sum(1 for product in self.products if self._is_low_stock(product))
        active_percent = (active / total * 100) if total else 0

        self.metric_value_labels["total"].setText(self._format_count(total))
        self.metric_value_labels["active"].setText(self._format_count(active))
        self.metric_value_labels["low"].setText(self._format_count(low))
        self.metric_value_labels["inactive"].setText(self._format_count(inactive))
        self.metric_subtitle_labels["total"].setText(f"+{min(total, 12)} tuần này")
        self.metric_subtitle_labels["active"].setText(f"{active_percent:.1f}% tổng tồn kho")

    def _refresh_entries_label(self) -> None:
        total = len(self.products)
        shown = len(self.filtered_products)
        if shown:
            self.entries_label.setText(f"Hiển thị 1-{shown} / {self._format_count(total)} sản phẩm")
        else:
            self.entries_label.setText(f"Không có sản phẩm phù hợp")

    def _category_name(self, product) -> str:
        category_id = get_value(product, "category_id")
        if category_id is None:
            return "Chưa phân loại"
        return self.category_names.get(int(category_id), "Chưa phân loại")

    def _is_low_stock(self, product) -> bool:
        if get_value(product, "status") != PRODUCT_STATUS_ACTIVE:
            return False
        quantity = int(get_value(product, "quantity", 0) or 0)
        minimum = int(get_value(product, "min_quantity", 0) or 0)
        return quantity <= minimum

    def _status_style(self, product) -> tuple[str, str, str]:
        status = get_value(product, "status")
        quantity = int(get_value(product, "quantity", 0) or 0)
        minimum = int(get_value(product, "min_quantity", 0) or 0)
        if status == PRODUCT_STATUS_INACTIVE:
            return "Ngừng bán", "#77768c", "#eceeff"
        if quantity <= 0:
            return "Hết hàng", "#c81919", "#fff0ed"
        if quantity <= minimum:
            return "Sắp hết", "#a94608", "#ffe9d8"
        return "Đang bán", "#16895a", "#d7fae9"

    def _format_count(self, value: Any) -> str:
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return "0"

    def _format_price(self, value: Any) -> str:
        amount = self._to_decimal(value)
        rounded = int(amount.quantize(Decimal("1")))
        return f"{rounded:,} VND"

    def _to_decimal(self, value: Any) -> Decimal:
        try:
            return Decimal(str(value or 0))
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0")


class ProductEditorDialog(QDialog):
    def __init__(self, categories: list[Any], product=None, parent=None):
        super().__init__(parent)
        self.categories = categories
        self.product = product
        self.setWindowTitle("Chỉnh sửa sản phẩm" if product is not None else "Thêm sản phẩm")
        self.setMinimumWidth(560)
        self.setStyleSheet(PRODUCT_STYLESHEET)
        self._build_ui()
        if product is not None:
            self._load_product(product)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(16)

        title = QLabel("Chỉnh sửa sản phẩm" if self.product is not None else "Thêm sản phẩm")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("VD: SP001")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nhập tên sản phẩm")
        self.category_combo = QComboBox()
        self.category_combo.addItem("Không có danh mục", None)
        for category in self.categories:
            self.category_combo.addItem(str(get_value(category, "name")), get_value(category, "id"))
        self.cost_price_input = self._money_spinbox()
        self.price_input = self._money_spinbox()
        self.quantity_input = QSpinBox()
        self.quantity_input.setMaximum(1_000_000)
        self.min_quantity_input = QSpinBox()
        self.min_quantity_input.setMaximum(1_000_000)
        self.min_quantity_input.setValue(10)
        self.image_input = QLineEdit()
        self.image_input.setPlaceholderText("Đường dẫn ảnh sản phẩm")
        self.status_combo = QComboBox()
        self.status_combo.addItem("Đang bán", PRODUCT_STATUS_ACTIVE)
        self.status_combo.addItem("Ngừng bán", PRODUCT_STATUS_INACTIVE)

        image_row = QWidget()
        image_layout = QHBoxLayout(image_row)
        image_layout.setContentsMargins(0, 0, 0, 0)
        browse = QPushButton("Chọn ảnh")
        browse.setObjectName("ProductOutlineButton")
        browse.clicked.connect(self.browse_image)
        image_layout.addWidget(self.image_input, 1)
        image_layout.addWidget(browse)

        form.addRow("Mã sản phẩm *", self.code_input)
        form.addRow("Tên sản phẩm *", self.name_input)
        form.addRow("Danh mục", self.category_combo)
        form.addRow("Giá nhập", self.cost_price_input)
        form.addRow("Giá bán", self.price_input)
        form.addRow("Số lượng tồn", self.quantity_input)
        form.addRow("Tồn tối thiểu", self.min_quantity_input)
        form.addRow("Ảnh sản phẩm", image_row)
        form.addRow("Trạng thái", self.status_combo)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        save_button = buttons.button(QDialogButtonBox.StandardButton.Save)
        cancel_button = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        if save_button is not None:
            save_button.setText("Lưu")
            save_button.setObjectName("ProductPrimaryButton")
        if cancel_button is not None:
            cancel_button.setText("Hủy")
            cancel_button.setObjectName("ProductOutlineButton")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def browse_image(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn ảnh sản phẩm",
            "",
            "Ảnh (*.png *.jpg *.jpeg *.bmp)",
        )
        if file_path:
            self.image_input.setText(file_path)

    def data(self) -> dict[str, Any]:
        return {
            "product_code": self.code_input.text(),
            "name": self.name_input.text(),
            "category_id": self.category_combo.currentData(),
            "cost_price": self.cost_price_input.value(),
            "price": self.price_input.value(),
            "quantity": self.quantity_input.value(),
            "min_quantity": self.min_quantity_input.value(),
            "image": self.image_input.text().strip() or None,
            "status": self.status_combo.currentData(),
        }

    def _load_product(self, product) -> None:
        self.code_input.setText(str(get_value(product, "product_code", "")))
        self.name_input.setText(str(get_value(product, "name", "")))
        category_index = self.category_combo.findData(get_value(product, "category_id"))
        self.category_combo.setCurrentIndex(max(category_index, 0))
        self.cost_price_input.setValue(float(get_value(product, "cost_price", 0) or 0))
        self.price_input.setValue(float(get_value(product, "price", 0) or 0))
        self.quantity_input.setValue(int(get_value(product, "quantity", 0) or 0))
        self.min_quantity_input.setValue(int(get_value(product, "min_quantity", 10) or 10))
        self.image_input.setText(str(get_value(product, "image", "") or ""))
        status_index = self.status_combo.findData(get_value(product, "status"))
        self.status_combo.setCurrentIndex(max(status_index, 0))

    def _money_spinbox(self) -> QDoubleSpinBox:
        spinbox = QDoubleSpinBox()
        spinbox.setMaximum(999_999_999)
        spinbox.setDecimals(2)
        spinbox.setSingleStep(1000)
        return spinbox
