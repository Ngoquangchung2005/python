from __future__ import annotations

from pathlib import Path
from typing import Any

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPen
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

from app.controllers.category_controller import CategoryController
from app.controllers.product_controller import ProductController
from app.views.ui_helpers import add_shadow, apply_app_style, get_value, show_response


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


CATEGORY_STYLESHEET = """
QWidget#CategoryRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#CategoryTitle {
    color: #0b1022;
    font-size: 32px;
    font-weight: 900;
}
QLabel#CategorySubtitle {
    color: #373447;
    font-size: 14px;
}
QFrame#CategoryPanel, QFrame#CategorySideCard {
    background: #ffffff;
    border: 1px solid #e9e4f3;
    border-radius: 18px;
}
QFrame#CategoryMetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#CategoryMetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#CategoryAlertMetricItem {
    background: #fff7f6;
    border: 1px solid #ffd9d4;
    border-radius: 14px;
}
QFrame#CategoryMetricDivider {
    background: #ece8f4;
    border: none;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 19px;
    font-weight: 850;
}
QLineEdit#CategorySearch, QLineEdit#CategoryInput, QComboBox#CategoryFilter {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 14px;
    padding: 11px 14px;
    color: #333143;
    font-size: 14px;
}
QLineEdit#CategorySearch:focus, QComboBox#CategoryFilter:focus {
    border: 1px solid #7d55f0;
    background: #ffffff;
}
QComboBox#CategoryFilter {
    padding-right: 30px;
}
QComboBox#CategoryFilter::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border: none;
    border-top-right-radius: 14px;
    border-bottom-right-radius: 14px;
}
QComboBox#CategoryFilter::down-arrow {
    image: none;
    width: 0;
    height: 0;
}
QFrame#CategoryToolbar {
    background: #fbfaff;
    border: 1px solid #ede8f6;
    border-radius: 16px;
}
QPushButton#CategoryPrimaryButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#CategoryPrimaryButton:hover {
    background: #4f0abd;
}
QPushButton#CategoryOutlineButton {
    background: #ffffff;
    color: #19162b;
    border: 1px solid #cfc6df;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 750;
}
QPushButton#CategoryOutlineButton:hover {
    background: #f5f1ff;
    border-color: #cbbdf5;
    color: #5c0bdc;
}
QPushButton#CategoryDangerButton {
    background: #fff0ed;
    color: #bd3500;
    border: 1px solid #f3c3b7;
    border-radius: 10px;
    padding: 9px 14px;
    font-weight: 750;
}
QPushButton#CategoryDangerButton:hover {
    background: #ffe2dc;
}
QTableWidget#CategoryTable {
    background: #ffffff;
    border: 1px solid #e7e2f0;
    border-radius: 14px;
    gridline-color: #ece8f5;
    selection-background-color: #efe8ff;
    alternate-background-color: #fbfaff;
    color: #101326;
}
QTableWidget#CategoryTable::item {
    padding: 10px 12px;
    border-bottom: 1px solid #f0edf6;
}
QTableWidget#CategoryTable::item:selected {
    color: #101326;
    background: #eee9ff;
}
QHeaderView::section {
    background: #f4f1ff;
    color: #211d32;
    border: none;
    border-bottom: 1px solid #e2dcef;
    padding: 13px 10px;
    font-size: 12px;
    font-weight: 800;
}
QFrame#OverviewFooter {
    background: #f6f3ff;
    border: none;
    border-bottom-left-radius: 18px;
    border-bottom-right-radius: 18px;
}
"""


class CategoryFormDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        title: str,
        category: Any | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(440)
        self.setStyleSheet(CATEGORY_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(16)

        title_label = QLabel(title)
        title_label.setObjectName("PanelTitle")
        layout.addWidget(title_label)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background: #ebe7f2;")
        layout.addWidget(divider)

        name_label = QLabel("Tên danh mục *")
        name_label.setStyleSheet("font-weight: 800;")
        self.name_input = QLineEdit()
        self.name_input.setObjectName("CategoryInput")
        self.name_input.setPlaceholderText("Ví dụ: Bánh kẹo")
        self.name_input.setText(str(get_value(category, "name", "")) if category else "")
        layout.addWidget(name_label)
        layout.addWidget(self.name_input)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Hủy")
        cancel.setObjectName("CategoryOutlineButton")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Lưu danh mục")
        save.setObjectName("CategoryPrimaryButton")
        save.clicked.connect(self._accept_if_valid)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def category_name(self) -> str:
        return self.name_input.text().strip()

    def _accept_if_valid(self) -> None:
        if not self.category_name():
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập tên danh mục.")
            self.name_input.setFocus()
            return
        self.accept()


class CategoryDonutChart(QWidget):
    def __init__(self, values: list[tuple[str, int, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.values = values
        self.setMinimumHeight(220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        size = min(self.width(), self.height()) - 62
        size = max(110, size)
        rect = QRectF((self.width() - size) / 2, 12, size, size)
        width = 20

        painter.setPen(QPen(QColor("#eeeaf5"), width))
        painter.drawArc(rect, 0, 360 * 16)

        total = sum(max(value, 0) for _, value, _ in self.values)
        start = 90 * 16
        if total:
            for _, value, color in self.values:
                if value <= 0:
                    continue
                span = int(-360 * 16 * value / total)
                painter.setPen(QPen(QColor(color), width))
                painter.drawArc(rect, start, span)
                start += span

        center = rect.adjusted(width + 10, width + 10, -width - 10, -width - 10)
        painter.setPen(QColor("#0b1022"))
        font = painter.font()
        font.setPointSize(18)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(center.adjusted(0, -8, 0, -8), Qt.AlignmentFlag.AlignCenter, str(total))
        font.setPointSize(10)
        font.setBold(False)
        painter.setFont(font)
        painter.drawText(center.adjusted(0, 22, 0, 22), Qt.AlignmentFlag.AlignCenter, "Tổng\nsản phẩm")


class CategoryWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = CategoryController()
        self.product_controller = ProductController()
        self.categories: list[Any] = []
        self.filtered_categories: list[Any] = []
        self.products: list[Any] = []
        self.product_counts: dict[int, int] = {}
        self.selected_id = None
        self.metric_value_labels: dict[str, QLabel] = {}
        self.metric_subtitle_labels: dict[str, QLabel] = {}

        self.setWindowTitle("Quản lý danh mục")
        self.resize(1120, 760)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + CATEGORY_STYLESHEET)
        self._build_ui()
        self.refresh_data()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("CategoryRoot")
        root.setStyleSheet(CATEGORY_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(22)

        layout.addWidget(self._header())
        layout.addWidget(self._metrics_row())

        layout.addWidget(self._category_list_panel(), 1)
        self.setCentralWidget(root)

    def _header(self) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        title = QLabel("Quản Lý Danh Mục")
        title.setObjectName("CategoryTitle")
        subtitle = QLabel("Quản lý nhóm sản phẩm trong siêu thị rõ ràng và dễ theo dõi hơn.")
        subtitle.setObjectName("CategorySubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        return wrapper

    def _metrics_row(self) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("CategoryMetricStrip")
        wrapper.setMinimumHeight(112)
        wrapper.setMaximumHeight(122)
        wrapper.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        add_shadow(wrapper)

        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(0)
        cards = [
            ("total", "TỔNG DANH MỤC", "0", "+0 tháng này", "category", "#6f28eb", "#efe5ff", False),
            ("active", "ĐANG CÓ SẢN PHẨM", "0", "", "product", "#087d55", "#dbfaea", False),
            ("with_products", "DANH MỤC CÓ HÀNG", "0", "0% phủ", "inventory", "#9a2f0b", "#fff1e8", False),
            ("empty", "DANH MỤC TRỐNG", "0", "Cần kiểm tra", "alert", "#d41414", "#ffe8e8", True),
        ]
        for index, (key, title, value, subtitle, icon, accent, fill, alert) in enumerate(cards):
            layout.addWidget(
                self._metric_item(key, title, value, subtitle, icon, accent, fill, alert),
                1,
            )
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("CategoryMetricDivider")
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
        alert: bool = False,
    ) -> QFrame:
        item = QFrame()
        item.setObjectName("CategoryAlertMetricItem" if alert else "CategoryMetricItem")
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
        title_label.setStyleSheet("font-size: 10px; font-weight: 850; color: #5f596f;")
        value_label = QLabel(value)
        value_label.setStyleSheet(
            f"font-size: 22px; font-weight: 950; color: {'#c81919' if alert else '#0b1022'};"
        )
        subtitle_label = QLabel(subtitle)
        subtitle_label.setWordWrap(False)
        subtitle_label.setStyleSheet(f"font-size: 10px; font-weight: 800; color: {accent};")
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

    def _category_list_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("CategoryPanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        toolbar = QFrame()
        toolbar.setObjectName("CategoryToolbar")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(14, 14, 14, 14)
        toolbar_layout.setSpacing(12)
        self.search_input = QLineEdit()
        self.search_input.setObjectName("CategorySearch")
        self.search_input.setPlaceholderText("Tìm danh mục theo tên...")
        self.search_input.setMinimumHeight(44)
        search_icon = ICON_DIR / "search.svg"
        if search_icon.exists():
            self.search_input.addAction(
                QIcon(str(search_icon)),
                QLineEdit.ActionPosition.LeadingPosition,
            )
        self.search_input.textChanged.connect(self.apply_filters)
        self.status_filter = QComboBox()
        self.status_filter.setObjectName("CategoryFilter")
        self.status_filter.addItem("Tất cả trạng thái", "all")
        self.status_filter.addItem("Có sản phẩm", "active")
        self.status_filter.addItem("Danh mục trống", "empty")
        self.status_filter.setMinimumHeight(44)
        self.status_filter.setFixedWidth(190)
        self.status_filter.currentIndexChanged.connect(self.apply_filters)
        refresh = QPushButton("Làm mới")
        refresh.setObjectName("CategoryOutlineButton")
        refresh.setMinimumHeight(44)
        refresh.setFixedWidth(118)
        refresh.clicked.connect(self.refresh_data)
        add = QPushButton("+  Thêm danh mục")
        add.setObjectName("CategoryPrimaryButton")
        add.setMinimumHeight(44)
        add.setFixedWidth(178)
        add.clicked.connect(self.add_category)
        toolbar_layout.addWidget(self.search_input, 2)
        toolbar_layout.addWidget(self.status_filter)
        toolbar_layout.addWidget(refresh)
        toolbar_layout.addWidget(add)
        toolbar_wrapper = QWidget()
        toolbar_wrapper_layout = QVBoxLayout(toolbar_wrapper)
        toolbar_wrapper_layout.setContentsMargins(24, 24, 24, 18)
        toolbar_wrapper_layout.addWidget(toolbar)
        layout.addWidget(toolbar_wrapper)

        self.table = QTableWidget()
        self.table.setObjectName("CategoryTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["MÃ", "TÊN DANH MỤC", "SẢN PHẨM", "TRẠNG THÁI", "NGÀY TẠO", "THAO TÁC"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setMinimumSectionSize(80)
        for column, width in {
            0: 92,
            2: 130,
            3: 150,
            4: 150,
            5: 180,
        }.items():
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setDefaultSectionSize(72)
        self.table.setMinimumHeight(600)
        layout.addWidget(self.table, 1)

        footer = QFrame()
        footer.setObjectName("OverviewFooter")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(22, 16, 22, 16)
        note = QLabel("Danh mục đang có sản phẩm sẽ không thể xóa trực tiếp.")
        note.setWordWrap(True)
        note.setStyleSheet("color: #3e394d;")
        self.entries_label = QLabel("Đang hiển thị 0/0")
        self.entries_label.setStyleSheet("color: #4a4557;")
        footer_layout.addWidget(note, 1)
        footer_layout.addWidget(self.entries_label)
        layout.addWidget(footer)
        return panel

    def _overview_panel(self) -> QFrame:
        self.overview_panel = QFrame()
        self.overview_panel.setObjectName("CategorySideCard")
        add_shadow(self.overview_panel)
        self.overview_layout = QVBoxLayout(self.overview_panel)
        self.overview_layout.setContentsMargins(28, 24, 28, 0)
        self.overview_layout.setSpacing(12)
        self._refresh_overview()
        return self.overview_panel

    def refresh_data(self) -> None:
        category_response = self.controller.get_all()
        if not show_response(self, category_response):
            return
        product_response = self.product_controller.get_all()
        if not product_response.success:
            self.products = []
        else:
            self.products = product_response.data or []

        self.categories = category_response.data or []
        self.product_counts = self._build_product_counts()
        self.apply_filters()
        self._refresh_metrics()
        self._refresh_overview()

    def apply_filters(self) -> None:
        keyword = self.search_input.text().strip().casefold() if hasattr(self, "search_input") else ""
        status = self.status_filter.currentData() if hasattr(self, "status_filter") else "all"

        rows = []
        for category in self.categories:
            name = str(get_value(category, "name", "")).casefold()
            count = self._product_count(category)
            if keyword and keyword not in name:
                continue
            if status == "active" and count <= 0:
                continue
            if status == "empty" and count > 0:
                continue
            rows.append(category)
        self.filtered_categories = rows
        self._fill_table()
        self._refresh_entries()

    def add_category(self) -> None:
        dialog = CategoryFormDialog(self._dialog_parent(), "Thêm danh mục")
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        response = self.controller.create(dialog.category_name())
        if show_response(self, response):
            self.refresh_data()

    def edit_category(self, category) -> None:
        category_id = get_value(category, "id")
        if category_id is None:
            return
        dialog = CategoryFormDialog(self._dialog_parent(), "Chỉnh sửa danh mục", category)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        response = self.controller.update(int(category_id), dialog.category_name())
        if show_response(self, response):
            self.refresh_data()

    def save_category(self) -> None:
        self.add_category()

    def _dialog_parent(self) -> QWidget:
        if hasattr(self, "table"):
            return self.table.window()
        return self

    def delete_category(self) -> None:
        if self.selected_id is None:
            return
        response = self.controller.delete(self.selected_id)
        if show_response(self, response):
            self.clear_form()
            self.refresh_data()

    def clear_form(self) -> None:
        self.selected_id = None
        if hasattr(self, "table"):
            self.table.clearSelection()

    def select_row(self, row: int, _column: int) -> None:
        if row < 0 or row >= len(self.filtered_categories):
            return
        category = self.filtered_categories[row]
        self.selected_id = get_value(category, "id")

    def _fill_table(self) -> None:
        self.table.setRowCount(len(self.filtered_categories))
        for row_index, category in enumerate(self.filtered_categories):
            count = self._product_count(category)
            values = [
                f"#{int(get_value(category, 'id') or 0):02d}",
                str(get_value(category, "name", "")),
                f"{count} sản phẩm",
                self._date_text(get_value(category, "created_at")),
            ]
            self._set_item(row_index, 0, values[0])
            self.table.setCellWidget(row_index, 1, self._category_name_cell(values[1], row_index))
            self._set_item(row_index, 2, values[2])
            self.table.setCellWidget(row_index, 3, self._status_badge(count))
            self._set_item(row_index, 4, values[3])
            self.table.setCellWidget(row_index, 5, self._actions_cell(category))
            self.table.setRowHeight(row_index, 72)

    def _set_item(self, row: int, column: int, value: str) -> None:
        item = QTableWidgetItem(value)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        self.table.setItem(row, column, item)

    def _category_name_cell(self, name: str, row_index: int) -> QWidget:
        wrapper = QWidget()
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(12)
        initial = (name.strip()[:1] or "?").upper()
        icon = QLabel(initial)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFixedSize(36, 36)
        icon.setStyleSheet("background: #eee9ff; color: #5c0bdc; border-radius: 10px; font-weight: 900;")
        label = QLabel(name)
        label.setStyleSheet("font-weight: 850; color: #101326;")
        label.setWordWrap(False)
        layout.addWidget(icon)
        layout.addWidget(label, 1)
        return wrapper

    def _status_badge(self, product_count: int) -> QWidget:
        active = product_count > 0
        text = "Có sản phẩm" if active else "Trống"
        color = "#006f4d" if active else "#93400c"
        bg = "#dcf6eb" if active else "#ffe9d8"
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel(text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedHeight(30)
        badge.setMinimumWidth(96)
        badge.setStyleSheet(
            f"background: {bg}; color: {color}; border: 1px solid {bg}; "
            "border-radius: 15px; padding: 0px 14px; font-weight: 850;"
        )
        layout.addWidget(badge)
        return wrapper

    def _actions_cell(self, category) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        edit = QPushButton("Sửa")
        edit.setObjectName("CategoryOutlineButton")
        edit.setFixedSize(78, 34)
        edit.clicked.connect(lambda _checked=False, item=category: self.edit_category(item))
        delete = QPushButton("Xóa")
        delete.setObjectName("CategoryDangerButton")
        delete.setFixedSize(78, 34)
        delete.clicked.connect(lambda _checked=False, item=category: self._delete_category_item(item))
        layout.addWidget(edit)
        layout.addWidget(delete)
        return wrapper

    def _select_category(self, category) -> None:
        self.edit_category(category)

    def _delete_category_item(self, category) -> None:
        self.selected_id = get_value(category, "id")
        self.delete_category()

    def _refresh_metrics(self) -> None:
        total = len(self.categories)
        with_products = sum(1 for category in self.categories if self._product_count(category) > 0)
        empty = total - with_products
        coverage = int(round((with_products / total) * 100)) if total else 0

        self.metric_value_labels["total"].setText(str(total))
        self.metric_value_labels["active"].setText(str(with_products))
        self.metric_value_labels["with_products"].setText(str(with_products))
        self.metric_value_labels["empty"].setText(str(empty))
        self.metric_subtitle_labels["total"].setText(f"+{min(total, 2)} trong tháng")
        self.metric_subtitle_labels["active"].setText(" ")
        self.metric_subtitle_labels["with_products"].setText(f"{coverage}% phủ sản phẩm")

    def _refresh_overview(self) -> None:
        if not hasattr(self, "overview_layout"):
            return
        while self.overview_layout.count():
            item = self.overview_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        title = QLabel("Tổng quan danh mục")
        title.setObjectName("PanelTitle")
        subtitle = QLabel("Phân bổ sản phẩm theo danh mục")
        subtitle.setStyleSheet("color: #373447;")
        self.overview_layout.addWidget(title)
        self.overview_layout.addWidget(subtitle)

        top_categories = sorted(
            self.categories,
            key=lambda category: self._product_count(category),
            reverse=True,
        )[:4]
        colors = ["#5c0bdc", "#007b55", "#b44a00", "#c8bdd4"]
        values = [
            (str(get_value(category, "name", "Khác")), self._product_count(category), colors[index])
            for index, category in enumerate(top_categories)
        ]
        self.overview_layout.addWidget(CategoryDonutChart(values))

        legend = QWidget()
        legend_layout = QVBoxLayout(legend)
        legend_layout.setContentsMargins(0, 0, 0, 0)
        legend_layout.setSpacing(8)
        total_products = sum(value for _, value, _ in values)
        for name, count, color in values:
            percent = int(round(count / total_products * 100)) if total_products else 0
            legend_layout.addWidget(self._legend_row(name, f"{percent}%", color))
        self.overview_layout.addWidget(legend)
        self.overview_layout.addStretch()

        footer = QFrame()
        footer.setObjectName("OverviewFooter")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(0, 14, 0, 14)
        latest = self.categories[-1] if self.categories else None
        most_used = top_categories[0] if top_categories else None
        footer_layout.addWidget(
            self._overview_stat("MỚI TẠO", str(get_value(latest, "name", "-"))[:18])
        )
        footer_layout.addWidget(
            self._overview_stat(
                "DÙNG NHIỀU NHẤT",
                f"{get_value(most_used, 'name', '-')} ({self._product_count(most_used) if most_used else 0})",
            )
        )
        self.overview_layout.addWidget(footer)

    def _legend_row(self, name: str, value: str, color: str) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        dot = QLabel()
        dot.setFixedSize(9, 9)
        dot.setStyleSheet(f"background: {color}; border-radius: 4px;")
        label = QLabel(f"{name} ({value})")
        label.setStyleSheet("color: #3d394e;")
        layout.addWidget(dot)
        layout.addWidget(label)
        layout.addStretch()
        return row

    def _overview_stat(self, title: str, value: str) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(18, 0, 18, 0)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 11px; font-weight: 900; color: #2e2a40;")
        value_label = QLabel(value)
        value_label.setStyleSheet("font-weight: 850; color: #101326;")
        value_label.setWordWrap(True)
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        return widget

    def _refresh_entries(self) -> None:
        self.entries_label.setText(
            f"Đang hiển thị {len(self.filtered_categories)}/{len(self.categories)}"
            if self.filtered_categories
            else f"Đang hiển thị 0/{len(self.categories)}"
        )

    def _build_product_counts(self) -> dict[int, int]:
        counts: dict[int, int] = {}
        for product in self.products:
            category_id = get_value(product, "category_id")
            if category_id is None:
                continue
            counts[int(category_id)] = counts.get(int(category_id), 0) + 1
        return counts

    def _product_count(self, category) -> int:
        if category is None:
            return 0
        category_id = get_value(category, "id")
        if category_id is None:
            return 0
        return self.product_counts.get(int(category_id), 0)

    def _date_text(self, value: Any) -> str:
        if hasattr(value, "strftime"):
            return value.strftime("%Y-%m-%d")
        return str(value or "-")
