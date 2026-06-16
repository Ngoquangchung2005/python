from decimal import Decimal
from typing import Any, Callable

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QFrame,
    QGraphicsDropShadowEffect,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.utils.formatters import format_currency_vnd, format_datetime


APP_STYLESHEET = """
QMainWindow, QWidget {
    background: #f7f5ff;
    color: #1f1f2e;
    font-family: Segoe UI, Arial;
    font-size: 13px;
}
QLabel {
    background: transparent;
    color: #1f1f2e;
}
QFrame#Shell {
    background: #ffffff;
    border: 2px solid #6d4de6;
    border-radius: 16px;
}
QFrame#Sidebar {
    background: #ffffff;
    border-right: 1px solid #ece8f8;
    border-radius: 12px;
}
QLabel#Brand {
    color: #5f3fd4;
    font-size: 18px;
    font-weight: 700;
}
QPushButton#NavButton {
    color: #4c4a5f;
    background: transparent;
    border: none;
    border-radius: 10px;
    padding: 10px 12px;
    text-align: left;
}
QPushButton#NavButton:hover {
    background: #f0ebff;
    color: #5f3fd4;
}
QPushButton#NavButton:checked {
    background: #6d4de6;
    color: #ffffff;
    font-weight: 700;
}
QFrame#Card {
    background: #ffffff;
    border: 1px solid #ebe7f7;
    border-radius: 12px;
}
QFrame#Hero {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6d4de6, stop:1 #7f5ff0);
    border-radius: 16px;
}
QLabel#HeroTitle {
    color: #ffffff;
    font-size: 24px;
    font-weight: 800;
}
QLabel#HeroSub {
    color: #f2ecff;
}
QLabel#PageTitle {
    font-size: 22px;
    font-weight: 800;
}
QLabel#SectionTitle {
    font-size: 15px;
    font-weight: 700;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
    background: #ffffff;
    border: 1px solid #ded8ef;
    border-radius: 8px;
    padding: 8px;
}
QPushButton {
    background: #f0ebff;
    border: none;
    border-radius: 9px;
    color: #5f3fd4;
    padding: 9px 12px;
    font-weight: 600;
}
QPushButton:hover {
    background: #e4dcff;
}
QPushButton#PrimaryButton {
    background: #6d4de6;
    color: #ffffff;
}
QPushButton#PrimaryButton:hover {
    background: #5c3fc5;
}
QPushButton#DangerButton {
    background: #ffe7ec;
    color: #bd2446;
}
QPushButton#DangerButton:hover {
    background: #ffd4de;
}
QTableWidget {
    background: #ffffff;
    border: 1px solid #ebe7f7;
    border-radius: 10px;
    gridline-color: #ebe7f7;
    selection-background-color: #eee8ff;
    color: #1f1f2e;
    alternate-background-color: #fbfaff;
}
QHeaderView::section {
    background: #f1ecff;
    color: #242033;
    border: none;
    padding: 8px;
    font-weight: 700;
}
"""


def apply_app_style(widget: QWidget) -> None:
    widget.setStyleSheet(APP_STYLESHEET)


def make_card(title: str, value: str, subtitle: str = "", accent: str = "#6d4de6") -> QFrame:
    frame = QFrame()
    frame.setObjectName("Card")
    frame.setMinimumHeight(108)
    frame.setStyleSheet(
        f"""
        QFrame#Card {{
            border-left: 5px solid {accent};
            background: #ffffff;
            border-radius: 12px;
        }}
        QLabel {{
            background: transparent;
        }}
        """
    )

    layout = QVBoxLayout(frame)
    layout.setContentsMargins(18, 14, 18, 14)
    title_label = QLabel(title)
    title_label.setStyleSheet("color: #676176; font-size: 12px;")
    value_label = QLabel(value)
    value_label.setStyleSheet("font-size: 22px; font-weight: 800; color: #1f1f2e;")
    sub_label = QLabel(subtitle)
    sub_label.setStyleSheet("color: #837c96;")

    layout.addWidget(title_label)
    layout.addWidget(value_label)
    layout.addWidget(sub_label)
    layout.addStretch()
    add_shadow(frame)
    return frame


def make_primary_button(text: str) -> QPushButton:
    button = QPushButton(text)
    button.setObjectName("PrimaryButton")
    return button


def make_page_header(title: str, subtitle: str = "") -> QWidget:
    wrapper = QWidget()
    layout = QVBoxLayout(wrapper)
    layout.setContentsMargins(0, 0, 0, 0)
    title_label = QLabel(title)
    title_label.setObjectName("PageTitle")
    layout.addWidget(title_label)
    if subtitle:
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("color: #6d7080;")
        layout.addWidget(subtitle_label)
    return wrapper


def fill_table(
    table: QTableWidget,
    rows: list[Any],
    columns: list[tuple[str, Callable[[Any], Any]]],
) -> None:
    table.setRowCount(0)
    table.setColumnCount(len(columns))
    table.setHorizontalHeaderLabels([title for title, _ in columns])

    for row_index, row_data in enumerate(rows):
        table.insertRow(row_index)
        for col_index, (_, extractor) in enumerate(columns):
            value = extractor(row_data)
            item = QTableWidgetItem(to_display_text(value))
            item.setFlags(item.flags() ^ Qt.ItemFlag.ItemIsEditable)
            table.setItem(row_index, col_index, item)

    table.resizeColumnsToContents()
    table.horizontalHeader().setStretchLastSection(True)


def show_response(parent: QWidget, response, success_title: str = "Thành công") -> bool:
    if response.success:
        if response.message:
            QMessageBox.information(parent, success_title, response.message)
        return True

    QMessageBox.warning(parent, "Lỗi", response.message or "Thao tác không thành công")
    return False


def show_error(parent: QWidget, message: str) -> None:
    QMessageBox.warning(parent, "Lỗi", message)


def show_info(parent: QWidget, message: str) -> None:
    QMessageBox.information(parent, "Thông báo", message)


def get_value(source: Any, field_name: str, default: Any = None) -> Any:
    if isinstance(source, dict):
        return source.get(field_name, default)
    return getattr(source, field_name, default)


def to_display_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, Decimal):
        return format_currency_vnd(value)
    if hasattr(value, "strftime"):
        return format_datetime(value)
    return str(value)


def add_shadow(widget: QWidget) -> None:
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(18)
    shadow.setOffset(0, 5)
    shadow.setColor(QColor(42, 32, 74, 38))
    widget.setGraphicsEffect(shadow)


def wrap_card(content: QWidget, title: str = "") -> QFrame:
    frame = QFrame()
    frame.setObjectName("Card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(16, 14, 16, 16)
    layout.setSpacing(10)
    if title:
        title_label = QLabel(title)
        title_label.setObjectName("SectionTitle")
        layout.addWidget(title_label)
    layout.addWidget(content)
    add_shadow(frame)
    return frame
