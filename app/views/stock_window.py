from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPixmap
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
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.controllers.category_controller import CategoryController
from app.controllers.product_controller import ProductController
from app.controllers.stock_controller import StockController
from app.views.scanner_dialog import scan_code_with_dialog
from app.views.ui_helpers import add_shadow, apply_app_style, get_value, show_error, show_response


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


STOCK_STYLESHEET = """
QWidget#StockRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#StockTitle {
    color: #0b1022;
    font-size: 24px;
    font-weight: 900;
}
QLabel#StockSubtitle {
    color: #373447;
    font-size: 13px;
}
QFrame#StockPanel, QFrame#StockSideCard {
    background: #ffffff;
    border: 1px solid #e9e4f3;
    border-radius: 18px;
}
QFrame#StockMetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#StockMetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#StockAlertMetricItem {
    background: #fff7f6;
    border: 1px solid #ffd9d4;
    border-radius: 14px;
}
QFrame#StockMetricDivider {
    background: #ece8f4;
    border: none;
}
QFrame#StockFilterPanel {
    background: #fbfaff;
    border: 1px solid #ede8f6;
    border-radius: 16px;
}
QFrame#StockTransactionCard {
    background: #ffffff;
    border: 1px solid #e9e4f3;
    border-top: 3px solid #7b35e9;
    border-radius: 18px;
}
QFrame#StockCriticalCard {
    background: #ffffff;
    border: 1px solid #f0d8d8;
    border-bottom: 3px solid #c81919;
    border-radius: 18px;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 18px;
    font-weight: 850;
}
QLineEdit#StockSearch, QComboBox#StockFilter, QTextEdit#StockText, QSpinBox#StockQty {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 14px;
    padding: 11px 14px;
    color: #333143;
}
QLineEdit#StockSearch:focus, QComboBox#StockFilter:focus {
    border: 1px solid #7d55f0;
    background: #ffffff;
}
QComboBox#StockFilter {
    padding-right: 30px;
}
QComboBox#StockFilter::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border: none;
    border-top-right-radius: 14px;
    border-bottom-right-radius: 14px;
}
QComboBox#StockFilter::down-arrow {
    image: none;
    width: 0;
    height: 0;
}
QTextEdit#StockText {
    min-height: 58px;
}
QPushButton#StockPrimaryButton {
    background: #7b35e9;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: 800;
}
QPushButton#StockPrimaryButton:hover {
    background: #6422d0;
}
QPushButton#StockOutlineButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #5c0bdc;
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: 800;
}
QPushButton#StockOutlineButton:hover {
    background: #f1ecff;
}
QPushButton#StockNeutralButton {
    background: #ffffff;
    color: #171329;
    border: 1px solid #d2c9e7;
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: 750;
}
QPushButton#StockNeutralButton:hover {
    background: #f5f1ff;
    border-color: #cbbdf5;
}
QPushButton#TinyActionButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #d6cef0;
    border-radius: 8px;
    padding: 6px 10px;
    font-weight: 800;
}
QPushButton#TinyActionButton:hover {
    background: #eee8ff;
    color: #5c0bdc;
}
QPushButton#AlertImportButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #d2c9e7;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 800;
}
QTableWidget#InventoryTable, QTableWidget#HistoryTable {
    background: #ffffff;
    border: 1px solid #e7e2f0;
    border-radius: 14px;
    gridline-color: #ece8f5;
    selection-background-color: #efe8ff;
    alternate-background-color: #fbfaff;
    color: #101326;
}
QTableWidget#InventoryTable::item, QTableWidget#HistoryTable::item {
    padding: 10px 12px;
    border-bottom: 1px solid #f0edf6;
}
QTableWidget#InventoryTable::item:selected, QTableWidget#HistoryTable::item:selected {
    color: #101326;
    background: #eee9ff;
}
QHeaderView::section {
    background: #f4f1ff;
    color: #211d32;
    border: none;
    border-bottom: 1px solid #e2dcef;
    padding: 13px 10px;
    font-size: 11px;
    font-weight: 800;
}
QFrame#LowAlertCard {
    background: #fff6f1;
    border: 1px solid #ffab7d;
    border-radius: 8px;
}
"""


class StockTransactionDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        products: list[Any],
        mode: str = "import",
        product_id: Any | None = None,
    ):
        super().__init__(parent)
        self.products = products
        self.product_by_id = {get_value(product, "id"): product for product in products}
        self.mode = mode
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setWindowTitle("Nhập kho" if mode == "import" else "Xuất kho")
        self.setStyleSheet(STOCK_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(14)

        title = QLabel("Nhập kho" if mode == "import" else "Xuất kho")
        title.setObjectName("PanelTitle")
        layout.addWidget(title)

        product_label = QLabel("Sản phẩm")
        product_label.setStyleSheet("font-weight: 800;")
        self.product_combo = QComboBox()
        self.product_combo.setObjectName("StockFilter")
        for product in products:
            label = f"{get_value(product, 'product_code')} - {get_value(product, 'name')}"
            self.product_combo.addItem(label, get_value(product, "id"))
        index = self.product_combo.findData(product_id)
        if index >= 0:
            self.product_combo.setCurrentIndex(index)
        self.product_combo.currentIndexChanged.connect(self._refresh_current_qty)

        layout.addWidget(product_label)
        layout.addWidget(self.product_combo)

        qty_row = QHBoxLayout()
        current_box = QVBoxLayout()
        current_label = QLabel("Tồn hiện tại")
        current_label.setStyleSheet("font-weight: 800; font-size: 11px;")
        self.current_qty_label = QLabel("--")
        self.current_qty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.current_qty_label.setStyleSheet(
            "background: #f0f1fb; border: 1px solid #d8d1e7; border-radius: 10px; padding: 11px;"
        )
        current_box.addWidget(current_label)
        current_box.addWidget(self.current_qty_label)

        qty_box = QVBoxLayout()
        qty_label = QLabel("Số lượng")
        qty_label.setStyleSheet("font-weight: 800; font-size: 11px;")
        self.quantity_input = QSpinBox()
        self.quantity_input.setObjectName("StockQty")
        self.quantity_input.setMinimum(1)
        self.quantity_input.setMaximum(1_000_000)
        qty_box.addWidget(qty_label)
        qty_box.addWidget(self.quantity_input)

        qty_row.addLayout(current_box)
        qty_row.addLayout(qty_box)
        layout.addLayout(qty_row)

        note_label = QLabel("Ghi chú")
        note_label.setStyleSheet("font-weight: 800; font-size: 11px;")
        self.note_input = QTextEdit()
        self.note_input.setObjectName("StockText")
        self.note_input.setPlaceholderText("Ghi chú tùy chọn cho giao dịch...")
        layout.addWidget(note_label)
        layout.addWidget(self.note_input)

        if mode == "export":
            hint = QLabel("Không thể xuất kho nếu số lượng tồn không đủ.")
            hint.setWordWrap(True)
            hint.setStyleSheet("background: #fff4ed; color: #93400c; border-radius: 8px; padding: 10px;")
            layout.addWidget(hint)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Hủy")
        cancel.setObjectName("StockNeutralButton")
        cancel.clicked.connect(self.reject)
        confirm = QPushButton("Xác nhận")
        confirm.setObjectName("StockPrimaryButton")
        confirm.clicked.connect(self._accept_if_valid)
        buttons.addWidget(cancel)
        buttons.addWidget(confirm)
        layout.addLayout(buttons)
        self._refresh_current_qty()

    def transaction_data(self) -> tuple[Any, int, str]:
        return (
            self.product_combo.currentData(),
            self.quantity_input.value(),
            self.note_input.toPlainText().strip(),
        )

    def _refresh_current_qty(self) -> None:
        product = self.product_by_id.get(self.product_combo.currentData())
        if product is None:
            self.current_qty_label.setText("--")
            return
        self.current_qty_label.setText(str(get_value(product, "quantity", 0)))

    def _accept_if_valid(self) -> None:
        product_id, quantity, _note = self.transaction_data()
        if product_id is None:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng chọn sản phẩm.")
            return
        if self.mode == "export":
            product = self.product_by_id.get(product_id)
            current_qty = int(get_value(product, "quantity", 0) or 0)
            if quantity > current_qty:
                QMessageBox.warning(self, "Không đủ tồn kho", "Số lượng xuất lớn hơn tồn hiện tại.")
                return
        self.accept()


class StockWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.stock_controller = StockController()
        self.product_controller = ProductController()
        self.category_controller = CategoryController()
        self.products: list[Any] = []
        self.filtered_products: list[Any] = []
        self.categories: list[Any] = []
        self.category_names: dict[int, str] = {}
        self.logs: list[Any] = []
        self.selected_product_id = None
        self.metric_value_labels: dict[str, QLabel] = {}

        self.setWindowTitle("Quản lý tồn kho")
        self.resize(1180, 760)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + STOCK_STYLESHEET)
        self._build_ui()
        self.reload_all()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("StockRoot")
        root.setStyleSheet(STOCK_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        layout.addWidget(self._header())
        layout.addWidget(self._metrics_row())
        layout.addWidget(self._filter_bar())

        layout.addWidget(self._inventory_panel(), 2)

        lower = QHBoxLayout()
        lower.setSpacing(22)
        lower.addWidget(self._low_stock_panel(), 1)
        lower.addWidget(self._history_panel(), 2)
        layout.addLayout(lower, 1)
        self.setCentralWidget(root)

    def _header(self) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        title = QLabel("Quản Lý Tồn Kho")
        title.setObjectName("StockTitle")
        subtitle = QLabel("Theo dõi tồn kho, nhập xuất hàng, cảnh báo sắp hết và lịch sử giao dịch.")
        subtitle.setObjectName("StockSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        return wrapper

    def _metrics_row(self) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("StockMetricStrip")
        wrapper.setMinimumHeight(112)
        wrapper.setMaximumHeight(122)
        wrapper.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        add_shadow(wrapper)

        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(0)
        cards = [
            ("total", "TỔNG TỒN KHO", "0", "inventory", "#5c0bdc", "#eee8ff", False),
            ("imports", "NHẬP HÔM NAY", "0", "plus", "#007b55", "#e0f8ec", False),
            ("exports", "XUẤT HÔM NAY", "0", "sales", "#5c0bdc", "#eee8ff", False),
            ("low", "SẮP HẾT HÀNG", "0", "alert", "#bd4300", "#fff0e9", True),
            ("out", "HẾT HÀNG", "0", "alert", "#c81919", "#ffe8e8", True),
        ]
        for index, (key, title, value, icon, accent, fill, critical) in enumerate(cards):
            layout.addWidget(self._metric_item(key, title, value, icon, accent, fill, critical), 1)
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("StockMetricDivider")
                divider.setFixedWidth(1)
                divider.setFixedHeight(58)
                layout.addWidget(divider, 0, Qt.AlignmentFlag.AlignVCenter)
        return wrapper

    def _metric_item(
        self,
        key: str,
        title: str,
        value: str,
        icon: str,
        accent: str,
        fill: str,
        critical: bool,
    ) -> QFrame:
        item = QFrame()
        item.setObjectName("StockAlertMetricItem" if critical else "StockMetricItem")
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
        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(5)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 10px; font-weight: 850; color: #5f596f;")
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 22px; font-weight: 950; color: {accent};")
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

    def _filter_bar(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("StockFilterPanel")
        add_shadow(panel)
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("StockSearch")
        self.search_input.setPlaceholderText("Tìm sản phẩm, mã hàng hoặc danh mục...")
        self.search_input.setMinimumHeight(44)
        search_icon = ICON_DIR / "search.svg"
        if search_icon.exists():
            self.search_input.addAction(
                QIcon(str(search_icon)),
                QLineEdit.ActionPosition.LeadingPosition,
            )
        self.search_input.textChanged.connect(self.apply_filters)
        self.category_filter = QComboBox()
        self.category_filter.setObjectName("StockFilter")
        self.category_filter.setMinimumHeight(44)
        self.category_filter.setFixedWidth(190)
        self.category_filter.currentIndexChanged.connect(self.apply_filters)
        self.status_filter = QComboBox()
        self.status_filter.setObjectName("StockFilter")
        self.status_filter.addItem("Tất cả trạng thái", "all")
        self.status_filter.addItem("Cảnh báo tồn kho", "alert")
        self.status_filter.addItem("Còn hàng", "available")
        self.status_filter.addItem("Sắp hết", "low")
        self.status_filter.addItem("Hết hàng", "out")
        self.status_filter.setMinimumHeight(44)
        self.status_filter.setFixedWidth(190)
        self.status_filter.currentIndexChanged.connect(self.apply_filters)

        refresh = QPushButton("Làm mới")
        refresh.setObjectName("StockNeutralButton")
        refresh.setMinimumHeight(44)
        refresh.setFixedWidth(116)
        refresh.clicked.connect(self.reload_all)
        manual_export = QPushButton("Xuất kho")
        manual_export.setObjectName("StockOutlineButton")
        manual_export.setMinimumHeight(44)
        manual_export.setFixedWidth(116)
        manual_export.clicked.connect(self.prepare_export)
        import_stock = QPushButton("Nhập kho")
        import_stock.setObjectName("StockPrimaryButton")
        import_stock.setMinimumHeight(44)
        import_stock.setFixedWidth(116)
        import_stock.clicked.connect(self.prepare_import)

        layout.addWidget(self.search_input, 2)
        layout.addWidget(self.category_filter)
        layout.addWidget(self.status_filter)
        layout.addWidget(refresh)
        layout.addWidget(manual_export)
        layout.addWidget(import_stock)
        return panel

    def _inventory_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("StockPanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 18)
        layout.setSpacing(0)

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 22, 22, 22)
        title = QLabel("Tổng quan tồn kho")
        title.setObjectName("PanelTitle")
        view_all = QPushButton("Xem tất cả")
        view_all.setObjectName("TinyActionButton")
        view_all.clicked.connect(self.reload_all)
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(view_all)
        layout.addWidget(header)

        self.table = QTableWidget()
        self.table.setObjectName("InventoryTable")
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["ẢNH", "MÃ SP", "TÊN SẢN PHẨM", "DANH MỤC", "TỒN KHO", "TRẠNG THÁI", "THAO TÁC"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.cellClicked.connect(self.select_product_row)
        header_view = self.table.horizontalHeader()
        header_view.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header_view.setMinimumSectionSize(80)
        for column, width in {
            0: 92,
            1: 120,
            3: 170,
            4: 112,
            5: 142,
            6: 194,
        }.items():
            header_view.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setDefaultSectionSize(72)
        self.table.setMinimumHeight(500)
        layout.addWidget(self.table, 1)
        return panel

    def _low_stock_panel(self) -> QFrame:
        self.low_stock_panel = QFrame()
        self.low_stock_panel.setObjectName("StockSideCard")
        add_shadow(self.low_stock_panel)
        self.low_stock_layout = QVBoxLayout(self.low_stock_panel)
        self.low_stock_layout.setContentsMargins(22, 22, 22, 22)
        self.low_stock_layout.setSpacing(14)
        self._refresh_low_stock_alerts()
        return self.low_stock_panel

    def _history_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("StockPanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 18)
        layout.setSpacing(0)

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 22, 22, 22)
        title = QLabel("Lịch sử giao dịch tồn kho")
        title.setObjectName("PanelTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()
        layout.addWidget(header)

        self.log_table = QTableWidget()
        self.log_table.setObjectName("HistoryTable")
        self.log_table.setColumnCount(6)
        self.log_table.setHorizontalHeaderLabels(
            ["THỜI GIAN", "MÃ SP", "TÊN SẢN PHẨM", "LOẠI", "SỐ LƯỢNG", "GHI CHÚ"]
        )
        self.log_table.verticalHeader().setVisible(False)
        self.log_table.setShowGrid(True)
        self.log_table.setAlternatingRowColors(True)
        self.log_table.setWordWrap(False)
        self.log_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        history_header = self.log_table.horizontalHeader()
        history_header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for column, width in {
            0: 140,
            1: 100,
            3: 110,
            4: 100,
            5: 180,
        }.items():
            history_header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.log_table.setColumnWidth(column, width)
        history_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.log_table.setMaximumHeight(320)
        layout.addWidget(self.log_table)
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

    def load_products(self) -> None:
        response = self.product_controller.get_active_products()
        if not response.success:
            show_error(self, response.message)
            self.products = []
            return
        self.products = response.data or []
        self.apply_filters()
        self._refresh_metrics()
        self._refresh_low_stock_alerts()

    def refresh_logs(self) -> None:
        response = self.stock_controller.get_stock_logs()
        if not response.success:
            show_error(self, response.message)
            self.logs = []
        else:
            self.logs = response.data or []
        self._fill_log_table()
        self._refresh_metrics()

    def reload_all(self) -> None:
        self.load_categories()
        self.load_products()
        self.refresh_logs()

    def apply_filters(self) -> None:
        keyword = self.search_input.text().strip().casefold() if hasattr(self, "search_input") else ""
        category_id = self.category_filter.currentData() if hasattr(self, "category_filter") else None
        status = self.status_filter.currentData() if hasattr(self, "status_filter") else "all"

        rows = []
        for product in self.products:
            code = str(get_value(product, "product_code", "")).casefold()
            name = str(get_value(product, "name", "")).casefold()
            category_name = self._category_name(get_value(product, "category_id")).casefold()
            if keyword and keyword not in code and keyword not in name and keyword not in category_name:
                continue
            if category_id is not None and get_value(product, "category_id") != category_id:
                continue
            stock_status = self._stock_status_key(product)
            if status == "alert" and stock_status not in {"low", "out"}:
                continue
            if status not in {"all", "alert"} and stock_status != status:
                continue
            rows.append(product)
        self.filtered_products = rows
        self._fill_inventory_table()

    def prepare_import(self) -> None:
        self._open_transaction_dialog("import")

    def prepare_export(self) -> None:
        self._open_transaction_dialog("export")

    def _open_transaction_dialog(self, mode: str, product: Any | None = None) -> None:
        if not self.products:
            QMessageBox.warning(self, "Chưa có sản phẩm", "Không có sản phẩm để thực hiện giao dịch.")
            return

        product_id = get_value(product, "id", None) if product is not None else self.selected_product_id
        dialog = StockTransactionDialog(self._dialog_parent(), self.products, mode, product_id)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        selected_product_id, quantity, note = dialog.transaction_data()
        if mode == "export":
            response = self.stock_controller.export_stock(selected_product_id, quantity, note)
        else:
            response = self.stock_controller.import_stock(selected_product_id, quantity, note)
        if show_response(self, response):
            self.reload_all()

    def _dialog_parent(self) -> QWidget:
        if hasattr(self, "table"):
            return self.table.window()
        return self

    def confirm_transaction(self) -> None:
        self._open_transaction_dialog("import")

    def clear_transaction(self) -> None:
        self.selected_product_id = None

    def import_stock(self) -> None:
        self.prepare_import()

    def export_stock(self) -> None:
        self.prepare_export()

    def select_product_row(self, row: int, _column: int) -> None:
        if row < 0 or row >= len(self.filtered_products):
            return
        self._select_product(self.filtered_products[row])

    def scan_code(self) -> None:
        code = scan_code_with_dialog(self, expected_codes=self._known_product_codes())
        if not code:
            return
        self.search_input.setText(str(code))
        product = self._find_product_by_code(str(code))
        if product:
            self._select_product(product)

    def _known_product_codes(self) -> set[str]:
        return {
            str(get_value(product, "product_code", "")).strip()
            for product in self.products
            if str(get_value(product, "product_code", "")).strip()
        }

    def _fill_inventory_table(self) -> None:
        self.table.setRowCount(len(self.filtered_products))
        for row_index, product in enumerate(self.filtered_products):
            self.table.setCellWidget(row_index, 0, self._image_cell(product))
            values = [
                get_value(product, "product_code"),
                get_value(product, "name"),
                self._category_name(get_value(product, "category_id")),
            ]
            for column, value in enumerate(values):
                self._set_table_item(self.table, row_index, column + 1, str(value))
            self.table.setCellWidget(row_index, 4, self._qty_cell(product))
            self.table.setCellWidget(row_index, 5, self._status_badge(product))
            self.table.setCellWidget(row_index, 6, self._actions_cell(product))
            self.table.setRowHeight(row_index, 76)

    def _fill_log_table(self) -> None:
        rows = self.logs[:8]
        self.log_table.setRowCount(len(rows))
        for row_index, log in enumerate(rows):
            product = self._find_product_by_id(get_value(log, "product_id"))
            values = [
                self._date_time_text(get_value(log, "created_at")),
                get_value(product, "product_code", f"#{get_value(log, 'product_id')}") if product else f"#{get_value(log, 'product_id')}",
                get_value(product, "name", "Không rõ sản phẩm") if product else "Không rõ sản phẩm",
                "",
                self._signed_quantity(log),
                get_value(log, "note", ""),
            ]
            for column, value in enumerate(values):
                if column == 3:
                    self.log_table.setCellWidget(row_index, column, self._type_badge(get_value(log, "type")))
                else:
                    self._set_table_item(self.log_table, row_index, column, str(value))
            self.log_table.setRowHeight(row_index, 52)

    def _set_table_item(self, table: QTableWidget, row: int, column: int, value: str) -> None:
        item = QTableWidgetItem(value)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        if value.startswith("-") or value == "0":
            item.setForeground(QColor("#c81919"))
        elif value.startswith("+"):
            item.setForeground(QColor("#007b55"))
        table.setItem(row, column, item)

    def _image_cell(self, product) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        image = QLabel()
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image.setFixedSize(54, 54)
        image_path = get_value(product, "image")
        if image_path and Path(str(image_path)).exists():
            pixmap = QPixmap(str(image_path))
            if not pixmap.isNull():
                image.setPixmap(
                    pixmap.scaled(
                        54,
                        54,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
                layout.addWidget(image)
                return wrapper

        image.setText("ẢNH")
        image.setStyleSheet(
            "background: #e8edff; color: #747083; border-radius: 12px; "
            "font-size: 11px; font-weight: 850;"
        )
        layout.addWidget(image)
        return wrapper

    def _qty_cell(self, product) -> QWidget:
        quantity = int(get_value(product, "quantity", 0) or 0)
        minimum = int(get_value(product, "min_quantity", 0) or 0)
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        qty = QLabel(str(quantity))
        qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qty.setStyleSheet(
            f"font-weight: 800; color: {'#bd3500' if quantity <= minimum else '#0b1022'};"
        )
        min_label = QLabel(f"Tối thiểu:\n{minimum}")
        min_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        min_label.setStyleSheet("color: #6c6878; font-size: 11px;")
        layout.addWidget(qty)
        layout.addWidget(min_label)
        return wrapper

    def _status_badge(self, product) -> QWidget:
        key = self._stock_status_key(product)
        styles = {
            "available": ("Còn hàng", "#16895a", "#d7fae9"),
            "low": ("Sắp hết", "#a94608", "#ffe0ce"),
            "out": ("Hết hàng", "#c81919", "#ffe0dd"),
        }
        text, color, bg = styles[key]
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

    def _type_badge(self, log_type: str) -> QWidget:
        color = "#5c0bdc"
        bg = "#eee8ff"
        text = "Nhập" if log_type == "import" else "Xuất"
        wrapper = QWidget()
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel(text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(
            f"background: {bg}; color: {color}; border: 1px solid #bda7ff; "
            "border-radius: 5px; padding: 5px 10px;"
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
        actions = [
            ("Chọn", lambda: self._select_product(product)),
            ("Nhập", lambda: self._quick_import(product)),
            ("Xuất", lambda: self._quick_export(product)),
        ]
        for text, callback in actions:
            button = QPushButton(text)
            button.setObjectName("TinyActionButton")
            button.setFixedSize(58, 34)
            button.clicked.connect(callback)
            layout.addWidget(button)
        return wrapper

    def _refresh_metrics(self) -> None:
        total_stock = sum(int(get_value(product, "quantity", 0) or 0) for product in self.products)
        low = sum(1 for product in self.products if self._stock_status_key(product) == "low")
        out = sum(1 for product in self.products if self._stock_status_key(product) == "out")
        imports = sum(int(get_value(log, "quantity", 0) or 0) for log in self.logs if self._is_today_log(log, "import"))
        exports = sum(int(get_value(log, "quantity", 0) or 0) for log in self.logs if self._is_today_log(log, "export"))

        self.metric_value_labels["total"].setText(self._format_count(total_stock))
        self.metric_value_labels["low"].setText(str(low))
        self.metric_value_labels["out"].setText(str(out))
        self.metric_value_labels["imports"].setText(str(imports))
        self.metric_value_labels["exports"].setText(str(exports))

    def _refresh_low_stock_alerts(self) -> None:
        if not hasattr(self, "low_stock_layout"):
            return
        while self.low_stock_layout.count():
            item = self.low_stock_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        title = QLabel("Cảnh báo sắp hết hàng")
        title.setObjectName("PanelTitle")
        self.low_stock_layout.addWidget(title)

        low_products = [
            product for product in self.products if self._stock_status_key(product) in {"low", "out"}
        ][:4]
        if not low_products:
            empty = QLabel("Không có cảnh báo tồn kho")
            empty.setStyleSheet("color: #6c6878;")
            self.low_stock_layout.addWidget(empty)
        for product in low_products:
            self.low_stock_layout.addWidget(self._low_alert_card(product))

        self.low_stock_layout.addStretch()
        view_all = QPushButton("Xem tất cả cảnh báo")
        view_all.setObjectName("TinyActionButton")
        view_all.clicked.connect(lambda: self.status_filter.setCurrentIndex(self.status_filter.findData("alert")))
        self.low_stock_layout.addWidget(view_all, 0, Qt.AlignmentFlag.AlignCenter)

    def _low_alert_card(self, product) -> QFrame:
        card = QFrame()
        card.setObjectName("LowAlertCard")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        text = QVBoxLayout()
        name = QLabel(str(get_value(product, "name", "")))
        name.setStyleSheet("font-weight: 850; color: #101326;")
        quantity = int(get_value(product, "quantity", 0) or 0)
        minimum = int(get_value(product, "min_quantity", 0) or 0)
        detail_text = "Đã hết hàng" if quantity <= 0 else f"Còn {quantity} / tối thiểu {minimum}"
        detail = QLabel(detail_text)
        detail.setStyleSheet("color: #bd3500;")
        text.addWidget(name)
        text.addWidget(detail)
        button = QPushButton("Nhập")
        button.setObjectName("AlertImportButton")
        button.clicked.connect(lambda _checked=False, item=product: self._quick_import(item))
        layout.addLayout(text, 1)
        layout.addWidget(button)
        return card

    def _refresh_current_qty(self) -> None:
        if not hasattr(self, "product_combo"):
            return
        product = self._find_product_by_id(self.product_combo.currentData())
        if product is None:
            self.current_qty_label.setText("--")
            return
        self.current_qty_label.setText(str(get_value(product, "quantity", 0)))
        self.selected_product_id = get_value(product, "id")

    def _select_product(self, product) -> None:
        product_id = get_value(product, "id")
        self.selected_product_id = product_id
        if hasattr(self, "product_combo"):
            index = self.product_combo.findData(product_id)
            if index >= 0:
                self.product_combo.setCurrentIndex(index)
            self._refresh_current_qty()

    def _quick_import(self, product) -> None:
        self._select_product(product)
        self._open_transaction_dialog("import", product)

    def _quick_export(self, product) -> None:
        self._select_product(product)
        self._open_transaction_dialog("export", product)

    def _category_name(self, category_id) -> str:
        if category_id is None:
            return "Chưa phân loại"
        return self.category_names.get(int(category_id), "Chưa phân loại")

    def _stock_status_key(self, product) -> str:
        quantity = int(get_value(product, "quantity", 0) or 0)
        minimum = int(get_value(product, "min_quantity", 0) or 0)
        if quantity <= 0:
            return "out"
        if quantity <= minimum:
            return "low"
        return "available"

    def _find_product_by_code(self, product_code: str):
        for product in self.products:
            if str(get_value(product, "product_code")) == str(product_code):
                return product
        return None

    def _find_product_by_id(self, product_id):
        for product in self.products:
            if get_value(product, "id") == product_id:
                return product
        return None

    def _signed_quantity(self, log) -> str:
        quantity = int(get_value(log, "quantity", 0) or 0)
        return f"+{quantity}" if get_value(log, "type") == "import" else f"-{quantity}"

    def _date_time_text(self, value: Any) -> str:
        if hasattr(value, "strftime"):
            return value.strftime("%Y-%m-%d %H:%M")
        return str(value or "-")

    def _is_today_log(self, log, log_type: str) -> bool:
        if get_value(log, "type") != log_type:
            return False
        created_at = get_value(log, "created_at")
        if hasattr(created_at, "date"):
            return created_at.date() == date.today()
        return False

    def _format_count(self, value: Any) -> str:
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return "0"
