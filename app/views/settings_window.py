from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.settings_controller import SettingsController
from app.core.constants import ROLE_ADMIN
from app.views.ui_helpers import add_shadow, apply_app_style, get_value, show_error, show_response


SETTINGS_STYLESHEET = """
QWidget#SettingsRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#SettingsTitle {
    color: #0b1022;
    font-size: 30px;
    font-weight: 950;
}
QLabel#SettingsSubtitle {
    color: #4d485e;
    font-size: 14px;
}
QFrame#SettingsPanel {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 20px;
    font-weight: 950;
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
    color: #171329;
    border: 1px solid #d2c9e7;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 850;
}
QSpinBox, QDoubleSpinBox {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 10px;
    padding: 8px 10px;
    color: #302d40;
    min-height: 30px;
}
QTableWidget#SettingsTable {
    background: #ffffff;
    border: 1px solid #e7e2f0;
    border-radius: 14px;
    gridline-color: #eeeaf4;
    selection-background-color: #efe8ff;
}
QTableWidget#SettingsTable::item {
    padding: 10px;
}
QHeaderView::section {
    background: #f4f1ff;
    color: #211d32;
    border: none;
    padding: 13px 10px;
    font-size: 12px;
    font-weight: 850;
}
"""


class SettingsWindow(QMainWindow):
    def __init__(self, current_user: Any | None = None):
        super().__init__()
        self.current_user = current_user
        self.controller = SettingsController()
        self.rank_rows: list[dict[str, Any]] = []
        self.point_inputs: dict[str, QSpinBox] = {}
        self.discount_inputs: dict[str, QDoubleSpinBox] = {}

        self.setWindowTitle("Cài đặt hệ thống")
        self.resize(1100, 720)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + SETTINGS_STYLESHEET)
        if not self._has_admin_access():
            self._build_access_denied()
            return
        self._build_ui()
        self.load_settings()

    def _has_admin_access(self) -> bool:
        return str(get_value(self.current_user, "role", "")).casefold() == ROLE_ADMIN

    def _build_access_denied(self) -> None:
        root = QWidget()
        root.setObjectName("SettingsRoot")
        root.setStyleSheet(SETTINGS_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 26, 28, 28)
        layout.setSpacing(10)

        title = QLabel("Không có quyền truy cập")
        title.setObjectName("SettingsTitle")
        subtitle = QLabel("Chỉ quản trị viên được mở màn cài đặt hệ thống.")
        subtitle.setObjectName("SettingsSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()
        self.setCentralWidget(root)

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("SettingsRoot")
        root.setStyleSheet(SETTINGS_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 26, 28, 28)
        layout.setSpacing(18)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("Cài đặt hội viên")
        title.setObjectName("SettingsTitle")
        subtitle = QLabel("Quản lý điểm lên hạng và phần trăm giảm giá áp dụng khi thanh toán.")
        subtitle.setObjectName("SettingsSubtitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box, 1)

        reload_button = QPushButton("Làm mới")
        reload_button.setObjectName("OutlineButton")
        reload_button.clicked.connect(self.load_settings)
        save_button = QPushButton("Lưu cấu hình")
        save_button.setObjectName("PrimaryButton")
        save_button.clicked.connect(self.save_settings)
        header.addWidget(reload_button)
        header.addWidget(save_button)
        layout.addLayout(header)

        layout.addWidget(self._loyalty_panel(), 1)
        self.setCentralWidget(root)

    def _loyalty_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("SettingsPanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(14)

        title = QLabel("Cấu hình hạng hội viên")
        title.setObjectName("PanelTitle")
        note = QLabel(
            "Hạng được tính theo tổng điểm hiện tại của hội viên. Điểm tối thiểu phải tăng dần: Đồng < Bạc < Vàng < Kim cương."
        )
        note.setWordWrap(True)
        note.setStyleSheet("color: #4d485e;")
        layout.addWidget(title)
        layout.addWidget(note)

        self.table = QTableWidget()
        self.table.setObjectName("SettingsTable")
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["HẠNG", "ĐIỂM TỐI THIỂU", "GIẢM GIÁ", "GHI CHÚ"])
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 170)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 190)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, 160)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.setMinimumHeight(340)
        layout.addWidget(self.table, 1)

        footer = QLabel(
            "Ví dụ: Bạc từ 100 điểm giảm 2%, Vàng từ 300 điểm giảm 5%, Kim cương từ 700 điểm giảm 10%."
        )
        footer.setWordWrap(True)
        footer.setStyleSheet("background: #f7f2ff; color: #4d2eb3; border-radius: 12px; padding: 12px 14px;")
        layout.addWidget(footer)
        return panel

    def load_settings(self) -> None:
        response = self.controller.get_loyalty_settings()
        if not response.success:
            show_error(self, response.message)
            return
        self.rank_rows = response.data or []
        self._fill_table()

    def save_settings(self) -> None:
        rows = []
        for row in self.rank_rows:
            rank = str(row["rank_level"])
            rows.append(
                {
                    "rank_level": rank,
                    "min_points": self.point_inputs[rank].value(),
                    "discount_percent": Decimal(str(self.discount_inputs[rank].value())),
                }
            )

        response = self.controller.save_loyalty_settings(rows)
        if show_response(self, response):
            self.rank_rows = response.data or []
            self._fill_table()

    def _fill_table(self) -> None:
        self.point_inputs.clear()
        self.discount_inputs.clear()
        self.table.setRowCount(len(self.rank_rows))
        for index, row in enumerate(self.rank_rows):
            rank = str(row["rank_level"])
            rank_name = str(row.get("rank_name", rank))
            self._set_item(index, 0, rank_name)

            points = QSpinBox()
            points.setRange(0, 1_000_000_000)
            points.setSingleStep(10)
            points.setValue(int(row.get("min_points", 0) or 0))
            if index == 0:
                points.setEnabled(False)
            self.point_inputs[rank] = points
            self.table.setCellWidget(index, 1, points)

            discount = QDoubleSpinBox()
            discount.setRange(0, 100)
            discount.setDecimals(2)
            discount.setSingleStep(0.5)
            discount.setSuffix(" %")
            discount.setValue(self._to_float(row.get("discount_percent", 0)))
            self.discount_inputs[rank] = discount
            self.table.setCellWidget(index, 2, discount)

            self._set_item(index, 3, self._rank_note(index, row))
            self.table.setRowHeight(index, 68)

    def _rank_note(self, index: int, row: dict[str, Any]) -> str:
        rank_name = str(row.get("rank_name", ""))
        points = int(row.get("min_points", 0) or 0)
        discount = self._to_float(row.get("discount_percent", 0))
        if index == 0:
            return f"{rank_name} là hạng mặc định cho hội viên mới."
        return f"Từ {points:,} điểm: giảm {discount:g}% trên tổng đơn hàng."

    def _set_item(self, row: int, column: int, value: str) -> None:
        item = QTableWidgetItem(value)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        self.table.setItem(row, column, item)

    def _to_float(self, value: Any) -> float:
        try:
            return float(value or 0)
        except (InvalidOperation, TypeError, ValueError):
            return 0.0
