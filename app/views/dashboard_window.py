from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPen
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.auth_controller import AuthController
from app.controllers.category_controller import CategoryController
from app.controllers.product_controller import ProductController
from app.controllers.report_controller import ReportController
from app.core.constants import ROLE_ADMIN
from app.views.ai_assistant_bubble import AIAssistantBubble
from app.views.ui_helpers import (
    add_shadow,
    apply_app_style,
    get_value,
    make_card,
    make_page_header,
    make_primary_button,
    show_error,
    show_response,
    to_display_text,
    wrap_card,
)


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"
PERIOD_OPTIONS = (
    ("today", "Hôm nay"),
    ("week", "Tuần"),
    ("month", "Tháng"),
)


DASHBOARD_STYLESHEET = """
QMainWindow, QWidget#DashboardRoot, QWidget#DashboardContent {
    background: #f5f6fb;
    color: #111322;
    font-family: Segoe UI, Arial;
}
QFrame#AdminSidebar {
    background: #ffffff;
    border-right: 1px solid #e5e1ef;
}
QLabel#BrandTitle {
    color: #5b22df;
    font-size: 22px;
    font-weight: 900;
}
QLabel#BrandSubtitle {
    color: #6d6680;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0px;
}
QLabel#BrandIcon {
    background: #5f2eea;
    color: #ffffff;
    border-radius: 10px;
    font-weight: 900;
}
QFrame#UserProfileChip {
    background: #fbfaff;
    border: 1px solid #e6def6;
    border-radius: 18px;
}
QLabel#UserAvatarIcon {
    background: #5f2eea;
    border-radius: 15px;
}
QLabel#UserNameLabel {
    color: #171528;
    font-size: 12px;
    font-weight: 850;
}
QLabel#UserRoleLabel {
    color: #6d6680;
    font-size: 10px;
    font-weight: 700;
}
QPushButton#SideNavButton {
    color: #383247;
    background: transparent;
    border: none;
    border-left: 4px solid transparent;
    border-radius: 12px;
    padding: 11px 14px 11px 12px;
    text-align: left;
    font-weight: 650;
}
QPushButton#SideNavButton:hover {
    background: #f4f1ff;
    color: #5b22df;
}
QPushButton#SideNavButton:checked {
    background: #eeeaff;
    color: #5b22df;
    border-left: 4px solid #5f2eea;
    font-weight: 800;
}
QFrame#TopBar {
    background: #ffffff;
    border-bottom: 1px solid #ece8f3;
}
QLineEdit#GlobalSearch {
    background: #ffffff;
    border: 1px solid #ddd8eb;
    border-radius: 18px;
    padding: 9px 16px;
    color: #3f3a51;
}
QPushButton#TopIconButton {
    background: #ffffff;
    color: #302a3f;
    border: 1px solid #e4deef;
    border-radius: 15px;
    padding: 6px;
    font-weight: 700;
}
QPushButton#TopIconButton:hover {
    background: #f5f1ff;
    border-color: #d4c8f5;
}
QPushButton#SegmentButton {
    background: transparent;
    border: none;
    border-radius: 8px;
    padding: 8px 18px;
    color: #393246;
    font-weight: 650;
}
QPushButton#SegmentButton:checked {
    background: #5f2eea;
    color: #ffffff;
    font-weight: 800;
}
QPushButton#NewSaleButton {
    background: #5f2eea;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 800;
}
QPushButton#NewSaleButton:hover {
    background: #4d1fc6;
}
QPushButton#PrimaryActionButton {
    background: #5f2eea;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 16px;
    font-weight: 850;
}
QPushButton#PrimaryActionButton:hover {
    background: #4d1fc6;
}
QPushButton#SecondaryButton {
    background: #ffffff;
    color: #171329;
    border: 1px solid #d2c9e7;
    border-radius: 10px;
    padding: 10px 16px;
    font-weight: 800;
}
QPushButton#SecondaryButton:hover {
    background: #f5f1ff;
    border-color: #cbbdf5;
}
QFrame#MetricCard, QFrame#DashCard {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#MetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#MetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#AlertMetricItem {
    background: #fff7f6;
    border: 1px solid #ffd9d4;
    border-radius: 14px;
}
QFrame#MetricDivider {
    background: #ece8f4;
    border: none;
}
QFrame#AlertMetricCard {
    background: #ffffff;
    border: 1px solid #f0d8d8;
    border-left: 4px solid #c81919;
    border-radius: 18px;
}
QLabel#DashboardTitle {
    color: #111322;
    font-size: 29px;
    font-weight: 900;
}
QLabel#DashboardSubtitle {
    color: #5a5369;
    font-size: 13px;
}
QLabel#CardTitle {
    color: #111322;
    font-size: 17px;
    font-weight: 850;
}
QFrame#CardHeaderPill {
    background: #f8f5ff;
    border: 1px solid #efe8ff;
    border-radius: 14px;
}
QTableWidget#InventoryTable {
    background: #ffffff;
    border: 1px solid #e5e0f0;
    border-radius: 12px;
    gridline-color: #ece8f5;
    selection-background-color: #efe8ff;
    alternate-background-color: #faf9ff;
    color: #171528;
}
QTableWidget#InventoryTable::item {
    padding: 10px 12px;
    border-bottom: 1px solid #f0edf6;
}
QTableWidget#InventoryTable::item:selected {
    color: #171528;
    background: #eee9ff;
}
QHeaderView::section {
    background: #f4f1ff;
    color: #171528;
    border: none;
    border-bottom: 1px solid #e0dbef;
    padding: 12px 10px;
    font-size: 11px;
    font-weight: 850;
}
QPushButton#TableActionButton {
    background: #f0ebff;
    border: 1px solid #d9cff7;
    border-radius: 13px;
    color: #5b22df;
    padding: 6px 13px;
    font-size: 11px;
    font-weight: 800;
}
QPushButton#TableActionButton:hover {
    background: #e7ddff;
    border-color: #c8b8f6;
}
QPushButton#ActionTile {
    background: #f8f7fd;
    border: 1px solid #e2ddf0;
    border-radius: 8px;
    color: #211b31;
    padding: 10px 8px;
    font-size: 12px;
    font-weight: 800;
}
QPushButton#ActionTile:hover {
    background: #f0ebff;
    border-color: #cbbdf5;
    color: #5b22df;
}
QFrame#RevenueSummaryChip {
    background: #fbfaff;
    border: 1px solid #eee8fb;
    border-radius: 14px;
}
QFrame#StockAlertRow {
    background: #fff7f4;
    border: 1px solid #ffdcd2;
    border-radius: 10px;
}
QFrame#StockOkRow {
    background: #f7fbff;
    border: 1px solid #e2ebf7;
    border-radius: 10px;
}
QFrame#TopSellingRow {
    background: #f8f5ff;
    border: 1px solid #efe8ff;
    border-radius: 14px;
}
QFrame#TopSellingRow:hover {
    background: #f3eeff;
    border-color: #ddcffc;
}
QLabel#StockProductName {
    color: #111322;
    font-size: 12px;
    font-weight: 850;
}
QLabel#StockProductMeta {
    color: #6a6478;
    font-size: 11px;
}
QLabel#StockQtyLabel {
    color: #111322;
    font-size: 14px;
    font-weight: 900;
}
"""


class SalesBarChart(QWidget):
    def __init__(self, values: list[float], labels: list[str] | None = None, parent: QWidget | None = None):
        super().__init__(parent)
        self.values = values or [30, 55, 24, 70, 45, 82, 62]
        self.labels = labels or ["T2", "T3", "T4", "T5", "T6", "T7", "CN"][-len(self.values) :]
        self.setMinimumHeight(268)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        area = QRectF(18, 10, self.width() - 36, self.height() - 24)
        painter.setPen(QPen(QColor("#d8d5e5"), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(area, 10, 10)

        chart = area.adjusted(22, 34, -22, -44)
        painter.setPen(QPen(QColor("#e7e4ef"), 1))
        for index in range(5):
            y = chart.top() + chart.height() * index / 4
            painter.drawLine(int(chart.left()), int(y), int(chart.right()), int(y))

        max_value = max(max(self.values), 1)
        slot_width = chart.width() / len(self.values)
        bar_width = min(52, slot_width * 0.56)
        for index, value in enumerate(self.values):
            normalized = value / max_value
            height = chart.height() * (0.12 + normalized * 0.82)
            x = chart.left() + index * slot_width + (slot_width - bar_width) / 2
            y = chart.bottom() - height
            gradient = QLinearGradient(0, y, 0, chart.bottom())
            gradient.setColorAt(0, QColor("#9b5fe9"))
            gradient.setColorAt(1, QColor("#ece4fb"))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(gradient)
            painter.drawRoundedRect(QRectF(x, y, bar_width, height), 8, 8)

            painter.setPen(QColor("#6f6880"))
            painter.setFont(QFont("Segoe UI", 8))
            value_rect = QRectF(x - 18, y - 22, bar_width + 36, 16)
            painter.drawText(value_rect, Qt.AlignmentFlag.AlignCenter, self._short_money(value))

            painter.setPen(QColor("#4f4a60"))
            painter.setFont(QFont("Segoe UI", 9))
            label_rect = QRectF(
                chart.left() + index * slot_width,
                chart.bottom() + 10,
                slot_width,
                18,
            )
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, self.labels[index])

    def _short_money(self, value: float) -> str:
        amount = float(value or 0)
        if amount >= 1_000_000:
            return f"{amount / 1_000_000:.1f}tr"
        if amount >= 1_000:
            return f"{amount / 1_000:.0f}K"
        return f"{amount:.0f}"


class DonutChart(QWidget):
    def __init__(
        self,
        values: list[tuple[str, int, str]],
        total_label: str,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.values = values
        self.total_label = total_label
        self.setMinimumHeight(235)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        size = min(self.width(), self.height()) - 46
        size = max(120, size)
        rect = QRectF(
            (self.width() - size) / 2,
            10,
            size,
            size,
        )
        width = 20
        base_pen = QPen(QColor("#eeeaf5"), width)
        base_pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.setPen(base_pen)
        painter.drawArc(rect, 0, 360 * 16)

        total = sum(max(value, 0) for _, value, _ in self.values)
        start_angle = 90 * 16
        if total > 0:
            for _, value, color in self.values:
                if value <= 0:
                    continue
                span = int(-360 * 16 * (value / total))
                pen = QPen(QColor(color), width)
                pen.setCapStyle(Qt.PenCapStyle.FlatCap)
                painter.setPen(pen)
                painter.drawArc(rect, start_angle, span)
                start_angle += span

        center = rect.adjusted(width + 12, width + 12, -width - 12, -width - 12)
        painter.setPen(QColor("#080b1d"))
        font = QFont("Segoe UI", 20)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(center.adjusted(0, -12, 0, -4), Qt.AlignmentFlag.AlignCenter, self.total_label)
        painter.setPen(QColor("#2f2d3d"))
        painter.setFont(QFont("Segoe UI", 10))
        painter.drawText(center.adjusted(0, 24, 0, 18), Qt.AlignmentFlag.AlignCenter, "Tổng sản phẩm")


class ChangePasswordDialog(QDialog):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("Đổi mật khẩu")
        self.setModal(True)
        self.setMinimumWidth(430)
        self.setStyleSheet(DASHBOARD_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(12)

        title = QLabel("Đổi mật khẩu")
        title.setStyleSheet("font-size: 20px; font-weight: 900; color: #0b1022;")
        subtitle = QLabel("Cập nhật mật khẩu cho tài khoản đang đăng nhập.")
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #5d566c;")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.current_password_input = self._password_input("Nhập mật khẩu hiện tại")
        self.new_password_input = self._password_input("Nhập mật khẩu mới")
        self.confirm_password_input = self._password_input("Nhập lại mật khẩu mới")

        for label_text, widget in [
            ("Mật khẩu hiện tại", self.current_password_input),
            ("Mật khẩu mới", self.new_password_input),
            ("Xác nhận mật khẩu mới", self.confirm_password_input),
        ]:
            label = QLabel(label_text)
            label.setStyleSheet("font-weight: 850; color: #2f2b40;")
            layout.addWidget(label)
            layout.addWidget(widget)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Hủy")
        cancel.setObjectName("SecondaryButton")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Lưu mật khẩu")
        save.setObjectName("PrimaryActionButton")
        save.clicked.connect(self._accept_if_valid)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def form_data(self) -> dict[str, str]:
        return {
            "current_password": self.current_password_input.text(),
            "new_password": self.new_password_input.text(),
            "confirm_password": self.confirm_password_input.text(),
        }

    def _password_input(self, placeholder: str) -> QLineEdit:
        line_edit = QLineEdit()
        line_edit.setObjectName("GlobalSearch")
        line_edit.setEchoMode(QLineEdit.EchoMode.Password)
        line_edit.setPlaceholderText(placeholder)
        line_edit.setMinimumHeight(42)
        return line_edit

    def _accept_if_valid(self) -> None:
        data = self.form_data()
        if not data["current_password"] or not data["new_password"] or not data["confirm_password"]:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập đầy đủ các trường mật khẩu.")
            return
        if len(data["new_password"]) < 6:
            QMessageBox.warning(self, "Mật khẩu quá ngắn", "Mật khẩu mới phải có ít nhất 6 ký tự.")
            return
        if data["new_password"] != data["confirm_password"]:
            QMessageBox.warning(self, "Mật khẩu không khớp", "Mật khẩu xác nhận chưa trùng khớp.")
            return
        self.accept()


class DashboardWindow(QMainWindow):
    logout_requested = pyqtSignal()

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.auth_controller = AuthController()
        self.report_controller = ReportController()
        self.product_controller = ProductController()
        self.category_controller = CategoryController()
        self.current_page_owner = None
        self.nav_buttons: dict[str, QPushButton] = {}
        self.dashboard_period = "today"

        self.setWindowTitle("SuperPOS Admin" if self._is_admin() else "SuperPOS POS")
        self.setWindowIcon(self._make_icon("dashboard" if self._is_admin() else "sales", "#5b22df", 24))
        self.resize(1280, 860)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + DASHBOARD_STYLESHEET)
        self._build_ui()
        self.ai_bubble = AIAssistantBubble(self)
        self.refresh_dashboard()

    def _make_icon(self, name: str, color: str = "#5b22df", size: int = 18) -> QIcon:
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

    def _apply_button_icon(
        self,
        button: QPushButton,
        icon_name: str,
        color: str = "#5b22df",
        size: int = 18,
    ) -> None:
        icon = self._make_icon(icon_name, color, size)
        if icon.isNull():
            return
        button.setIcon(icon)
        button.setIconSize(QSize(size, size))

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("DashboardRoot")
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_sidebar())

        main = QWidget()
        main.setObjectName("DashboardContent")
        main_layout = QVBoxLayout(main)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(self._build_topbar())
        main_layout.addWidget(self._build_content(), 1)

        root_layout.addWidget(main, 1)
        self.setCentralWidget(root)

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().resizeEvent(event)
        if hasattr(self, "ai_bubble"):
            self.ai_bubble.reposition()

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("AdminSidebar")
        sidebar.setFixedWidth(252)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(10, 28, 10, 26)
        layout.setSpacing(8)

        brand = QWidget()
        brand_layout = QHBoxLayout(brand)
        brand_layout.setContentsMargins(20, 0, 12, 0)
        brand_layout.setSpacing(12)
        brand_icon = QLabel("POS")
        brand_icon.setObjectName("BrandIcon")
        brand_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_icon.setFixedSize(36, 36)
        brand_text = QVBoxLayout()
        brand_text.setSpacing(1)
        brand_title = QLabel("SuperPOS")
        brand_title.setObjectName("BrandTitle")
        brand_subtitle = QLabel("BẢNG QUẢN TRỊ" if self._is_admin() else "QUẦY BÁN HÀNG")
        brand_subtitle.setObjectName("BrandSubtitle")
        brand_text.addWidget(brand_title)
        brand_text.addWidget(brand_subtitle)
        brand_layout.addWidget(brand_icon)
        brand_layout.addLayout(brand_text, 1)
        layout.addWidget(brand)
        layout.addSpacing(38)

        if self._is_admin():
            menu_items = [
                ("Tổng quan", "dashboard", self.show_dashboard),
                ("Nhân viên", "employee", self.open_employee),
                ("Danh mục", "category", self.open_categories),
                ("Sản phẩm", "product", self.open_products),
                ("Tồn kho", "inventory", self.open_stock),
                ("Bán hàng", "sales", self.open_sale),
                ("Hội viên", "member", self.open_customers),
                ("Hóa đơn chờ", "invoices", self.open_pending_invoices),
                ("Hóa đơn", "invoices", self.open_invoices),
                ("Báo cáo", "reports", self.open_reports),
                ("Cài đặt", "settings", self.open_settings),
            ]
        else:
            menu_items = [
                ("Tổng quan", "dashboard", self.show_dashboard),
                ("Bán hàng", "sales", self.open_sale),
                ("Hội viên", "member", self.open_customers),
                ("Hóa đơn chờ", "invoices", self.open_pending_invoices),
                ("Hóa đơn", "invoices", self.open_invoices),
            ]

        for index, (text, icon, callback) in enumerate(menu_items):
            button = self._side_nav_button(text, icon)
            button.setChecked(index == 0)
            button.clicked.connect(
                lambda _checked=False, name=text, action=callback: self._navigate(
                    name,
                    action,
                )
            )
            self.nav_buttons[text] = button
            layout.addWidget(button)

        layout.addStretch()
        layout.addSpacing(18)

        change_password = self._side_nav_button("Đổi mật khẩu", "settings")
        change_password.setCheckable(False)
        change_password.clicked.connect(self.open_change_password_dialog)
        layout.addWidget(change_password)
        layout.addSpacing(6)

        logout = self._side_nav_button("Đăng xuất", "logout")
        logout.setCheckable(False)
        logout.clicked.connect(self._request_logout)
        layout.addWidget(logout)
        return sidebar

    def _request_logout(self) -> None:
        self.logout_requested.emit()

    def _side_nav_button(self, text: str, icon_name: str, callback=None) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("SideNavButton")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(42)
        button.setProperty("iconName", icon_name)
        self._apply_button_icon(button, icon_name, "#6d6680", 18)
        if callback is not None:
            button.clicked.connect(callback)
        return button

    def _build_topbar(self) -> QWidget:
        topbar = QFrame()
        topbar.setObjectName("TopBar")
        topbar.setFixedHeight(64)
        layout = QHBoxLayout(topbar)
        layout.setContentsMargins(32, 0, 32, 0)
        layout.setSpacing(12)

        self.global_search = QLineEdit()
        self.global_search.setObjectName("GlobalSearch")
        self.global_search.setPlaceholderText(
            "Tìm sản phẩm, hóa đơn, hội viên..."
            if self._is_admin()
            else "Tìm hóa đơn, hội viên hoặc mở bán hàng..."
        )
        self.global_search.setFixedWidth(460)
        self.global_search.addAction(
            self._make_icon("search", "#8b839a", 16),
            QLineEdit.ActionPosition.LeadingPosition,
        )
        self.global_search.returnPressed.connect(self.open_products if self._is_admin() else self.open_sale)
        layout.addWidget(self.global_search)
        layout.addStretch()

        for icon_name, tooltip, callback in [
            ("member", "Hội viên", self.open_customers),
        ]:
            button = QPushButton()
            button.setObjectName("TopIconButton")
            button.setToolTip(tooltip)
            button.setFixedSize(32, 32)
            self._apply_button_icon(button, icon_name, "#5b22df", 16)
            button.clicked.connect(callback)
            layout.addWidget(button)

        divider = QFrame()
        divider.setFixedSize(1, 26)
        divider.setStyleSheet("background: #ded9ee;")
        layout.addWidget(divider)

        layout.addWidget(self._user_profile_chip())
        password_button = QPushButton()
        password_button.setObjectName("TopIconButton")
        password_button.setToolTip("Đổi mật khẩu")
        password_button.setFixedSize(32, 32)
        self._apply_button_icon(password_button, "settings", "#5b22df", 16)
        password_button.clicked.connect(self.open_change_password_dialog)
        layout.addWidget(password_button)
        return topbar

    def _user_profile_chip(self) -> QFrame:
        chip = QFrame()
        chip.setObjectName("UserProfileChip")
        chip.setFixedHeight(38)
        chip.setMinimumWidth(176)
        chip.setToolTip(f"{self._display_name()} - {self._role_text()}")

        layout = QHBoxLayout(chip)
        layout.setContentsMargins(5, 4, 12, 4)
        layout.setSpacing(8)

        avatar = QLabel()
        avatar.setObjectName("UserAvatarIcon")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setFixedSize(30, 30)
        icon_name = "employee" if self._is_admin() else "sales"
        icon = self._make_icon(icon_name, "#ffffff", 16)
        if icon.isNull():
            avatar.setText(self._initials())
            avatar.setStyleSheet(
                "background: #5f2eea; color: #ffffff; border-radius: 15px; font-weight: 900;"
            )
        else:
            avatar.setPixmap(icon.pixmap(QSize(16, 16)))

        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(0)
        name = QLabel(self._display_name())
        name.setObjectName("UserNameLabel")
        name.setMaximumWidth(118)
        role = QLabel(self._role_text())
        role.setObjectName("UserRoleLabel")
        text_box.addWidget(name)
        text_box.addWidget(role)

        layout.addWidget(avatar)
        layout.addLayout(text_box, 1)
        return chip

    def _build_content(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.content = QWidget()
        self.content.setObjectName("DashboardContent")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(28, 34, 28, 34)
        self.content_layout.setSpacing(18)
        scroll.setWidget(self.content)
        return scroll

    def refresh_dashboard(self) -> None:
        self._clear_content()
        self._set_active_nav("Tổng quan")
        if self._is_admin():
            self._build_admin_dashboard()
        else:
            self._build_staff_dashboard()

    def show_dashboard(self) -> None:
        self.refresh_dashboard()

    def open_change_password_dialog(self) -> None:
        user_id = get_value(self.user, "id")
        if user_id is None:
            show_error(self, "Không xác định được tài khoản đang đăng nhập")
            return

        dialog = ChangePasswordDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.form_data()
        response = self.auth_controller.change_password(
            int(user_id),
            data["current_password"],
            data["new_password"],
            data["confirm_password"],
        )
        show_response(self, response)

    def _build_admin_dashboard(self) -> None:
        metrics = self._metrics()
        revenue_rows = self._revenue_rows()
        metrics = self._period_metrics(metrics, revenue_rows)
        products = self._load_products()
        category_names = self._load_category_names()
        stock_counts = self._stock_counts(products)

        self.content_layout.addWidget(self._dashboard_heading())
        self.content_layout.addWidget(self._metric_strip(metrics, stock_counts))
        self.content_layout.addSpacing(12)

        middle = QHBoxLayout()
        middle.setSpacing(18)
        middle.addWidget(self._sales_overview_card(revenue_rows), 2)
        middle.addWidget(self._stock_alert_card(products, category_names), 1)
        self.content_layout.addLayout(middle)

        self.content_layout.addWidget(self._inventory_updates_card(products, category_names))

        lower = QHBoxLayout()
        lower.setSpacing(18)
        lower.addWidget(self._quick_actions_card(), 1)
        lower.addWidget(self._top_selling_card(products, category_names), 1)
        self.content_layout.addLayout(lower)
        self.content_layout.addStretch()

    def _dashboard_heading(self) -> QWidget:
        wrapper = QWidget()
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        text_box = QVBoxLayout()
        text_box.setSpacing(3)
        title = QLabel("Tổng Quan Bán Hàng")
        title.setObjectName("DashboardTitle")
        subtitle = QLabel(f"Chào mừng {self._display_name()}. Đây là tình hình hoạt động {self._period_description()}.")
        subtitle.setObjectName("DashboardSubtitle")
        text_box.addWidget(title)
        text_box.addWidget(subtitle)
        layout.addLayout(text_box, 1)

        layout.addWidget(self._period_selector())
        new_sale = QPushButton("Tạo đơn mới")
        new_sale.setObjectName("NewSaleButton")
        self._apply_button_icon(new_sale, "plus", "#ffffff", 15)
        new_sale.clicked.connect(self.open_sale)
        layout.addWidget(new_sale)
        return wrapper

    def _period_selector(self) -> QFrame:
        container = QFrame()
        container.setStyleSheet(
            "QFrame { background: #ffffff; border: 1px solid #d8d1ea; border-radius: 8px; }"
        )
        layout = QHBoxLayout(container)
        layout.setContentsMargins(4, 3, 4, 3)
        layout.setSpacing(0)

        group = QButtonGroup(container)
        group.setExclusive(True)
        self.period_button_group = group
        for period, label in PERIOD_OPTIONS:
            button = QPushButton(label)
            button.setObjectName("SegmentButton")
            button.setCheckable(True)
            button.setChecked(period == self.dashboard_period)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda _checked=False, selected=period: self._set_dashboard_period(selected))
            group.addButton(button)
            layout.addWidget(button)
        return container

    def _set_dashboard_period(self, period: str) -> None:
        if period == self.dashboard_period:
            return
        self.dashboard_period = period
        self.refresh_dashboard()

    def _metric_strip(self, metrics: dict[str, Any], stock_counts: dict[str, int]) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("MetricStrip")
        wrapper.setMinimumHeight(116)
        wrapper.setMaximumHeight(124)
        wrapper.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        add_shadow(wrapper)

        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(0)

        cards = [
            (
                "SẢN PHẨM",
                self._format_count(metrics.get("active_product_count", 0)),
                "product",
                "+12%",
                "#7431f4",
                "#eee7ff",
                False,
            ),
            (
                "HÓA ĐƠN",
                self._format_count(metrics.get("invoice_count", 0)),
                "invoices",
                self._period_label(),
                "#2687d8",
                "#e4f3ff",
                False,
            ),
            (
                "DOANH THU",
                self._money_short(metrics.get("total_revenue", 0)),
                "revenue",
                self._period_label(),
                "#20a86b",
                "#ddfaee",
                False,
            ),
            (
                "HỘI VIÊN",
                self._format_count(metrics.get("total_customers", 0)),
                "member",
                "",
                "#923df2",
                "#f0e3ff",
                False,
            ),
            (
                "HỘI VIÊN VIP",
                self._format_count(metrics.get("gold_diamond_customers", 0)),
                "vip",
                "",
                "#d99911",
                "#fff5cc",
                False,
            ),
            (
                "SẮP HẾT HÀNG",
                f"{self._format_count(stock_counts['low_stock'])} mặt hàng",
                "alert",
                "Cần xử lý",
                "#d71919",
                "#fff0ed",
                True,
            ),
        ]

        for index, (title, value, icon, badge, accent, fill, alert) in enumerate(cards):
            layout.addWidget(self._metric_item(title, value, icon, badge, accent, fill, alert), 1)
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("MetricDivider")
                divider.setFixedWidth(1)
                divider.setFixedHeight(58)
                layout.addWidget(divider, 0, Qt.AlignmentFlag.AlignVCenter)
        return wrapper

    def _metric_item(
        self,
        title: str,
        value: str,
        icon: str,
        badge: str,
        accent: str,
        fill: str,
        alert: bool = False,
    ) -> QFrame:
        item = QFrame()
        item.setObjectName("AlertMetricItem" if alert else "MetricItem")
        item.setMinimumHeight(92)
        item.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(item)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(11)

        icon_label = QLabel(icon)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFixedSize(34, 34)
        icon_label.setStyleSheet(
            f"background: {fill}; color: {accent}; border-radius: 17px; font-weight: 900;"
        )
        metric_icon = self._make_icon(icon, accent, 17)
        if metric_icon.isNull():
            icon_label.setText(title.strip()[:1])
        else:
            icon_label.setPixmap(metric_icon.pixmap(QSize(17, 17)))
        layout.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignVCenter)

        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(5)

        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(6)
        title_label = QLabel(title)
        title_label.setStyleSheet(
            "color: #5f596f; font-size: 10px; font-weight: 850; letter-spacing: 0px;"
        )
        top.addWidget(title_label)
        if badge:
            badge_label = QLabel(badge)
            badge_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            badge_label.setStyleSheet(
                f"background: {fill}; color: {accent}; border-radius: 9px; padding: 3px 7px; "
                "font-size: 10px; font-weight: 800;"
            )
            top.addWidget(badge_label)
        top.addStretch()

        value_label = QLabel(value)
        value_label.setWordWrap(False)
        value_label.setStyleSheet(
            f"color: {'#c81919' if alert else '#080b1d'}; font-size: 21px; font-weight: 900;"
        )
        text_box.addLayout(top)
        text_box.addWidget(value_label)
        layout.addLayout(text_box, 1)
        return item

    def _sales_overview_card(self, revenue_rows: list[dict[str, Any]]) -> QFrame:
        values, labels = self._revenue_values(revenue_rows)
        title = self._revenue_card_title()
        card, layout = self._dashboard_card(title)
        header = self._card_header(title, self._period_label())
        layout.addWidget(header)
        layout.addWidget(self._revenue_summary(values))
        layout.addWidget(SalesBarChart(values, labels), 1)
        return card

    def _revenue_summary(self, values: list[float]) -> QWidget:
        wrapper = QWidget()
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        total = sum(values)
        highest = max(values) if values else 0
        average = total / len(values) if values else 0
        for label, value in [
            (self._period_total_label(), self._money_short(total)),
            ("Cao nhất", self._money_short(highest)),
            ("Trung bình/ngày", self._money_short(average)),
        ]:
            layout.addWidget(self._revenue_summary_chip(label, value), 1)
        return wrapper

    def _revenue_summary_chip(self, label: str, value: str) -> QFrame:
        chip = QFrame()
        chip.setObjectName("RevenueSummaryChip")
        chip.setMinimumHeight(58)
        chip_layout = QVBoxLayout(chip)
        chip_layout.setContentsMargins(16, 10, 16, 10)
        chip_layout.setSpacing(4)
        label_widget = QLabel(label)
        label_widget.setStyleSheet("color: #6a6478; font-size: 10px; font-weight: 750;")
        value_widget = QLabel(value)
        value_widget.setStyleSheet("color: #111322; font-size: 15px; font-weight: 950;")
        chip_layout.addWidget(label_widget)
        chip_layout.addWidget(value_widget)
        return chip

    def _stock_alert_card(
        self,
        products: list[Any],
        category_names: dict[int, str],
    ) -> QFrame:
        card, layout = self._dashboard_card("Cảnh báo tồn kho")
        layout.addWidget(self._stock_alert_header())

        rows = self._stock_alert_rows(products)
        if not rows:
            empty = QLabel("Chưa có sản phẩm trong kho")
            empty.setStyleSheet("color: #6f6b80;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(empty, 1)
            return card

        urgent_count = sum(1 for product in rows if self._stock_state(product)[0] != "Ổn")
        summary = QLabel(
            f"{urgent_count} sản phẩm cần xử lý" if urgent_count else "Kho đang ổn, chưa có cảnh báo"
        )
        summary.setStyleSheet(
            f"color: {'#c81919' if urgent_count else '#16895a'}; font-size: 12px; font-weight: 850;"
        )
        layout.addWidget(summary)

        for product in rows[:4]:
            layout.addWidget(self._stock_alert_row(product, category_names))
        layout.addStretch()
        return card

    def _stock_alert_header(self) -> QWidget:
        header, layout = self._card_header_shell()
        title = QLabel("Cảnh báo tồn kho")
        title.setObjectName("CardTitle")
        action = QPushButton("Nhập kho")
        action.setObjectName("TableActionButton")
        action.setCursor(Qt.CursorShape.PointingHandCursor)
        action.setFixedHeight(32)
        action.setMinimumWidth(104)
        self._apply_button_icon(action, "inventory", "#5b22df", 15)
        action.clicked.connect(self.open_stock)
        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(action)
        return header

    def _stock_alert_rows(self, products: list[Any]) -> list[Any]:
        active = [product for product in products if get_value(product, "status", "active") == "active"]
        urgent = [
            product
            for product in active
            if int(get_value(product, "quantity", 0) or 0)
            <= int(get_value(product, "min_quantity", 0) or 0)
        ]
        if urgent:
            return sorted(
                urgent,
                key=lambda product: (
                    int(get_value(product, "quantity", 0) or 0) > 0,
                    int(get_value(product, "quantity", 0) or 0),
                ),
            )
        return sorted(
            active,
            key=lambda product: int(get_value(product, "quantity", 0) or 0),
        )[:4]

    def _stock_alert_row(self, product, category_names: dict[int, str]) -> QFrame:
        state, color, bg = self._stock_state(product)
        row = QFrame()
        row.setObjectName("StockOkRow" if state == "Ổn" else "StockAlertRow")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)

        dot = QLabel()
        dot.setFixedSize(10, 10)
        dot.setStyleSheet(f"background: {color}; border-radius: 5px;")

        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(3)
        name = QLabel(str(get_value(product, "name", "Sản phẩm")))
        name.setObjectName("StockProductName")
        name.setWordWrap(True)
        category = QLabel(self._category_name(product, category_names))
        category.setObjectName("StockProductMeta")
        text_box.addWidget(name)
        text_box.addWidget(category)

        quantity = int(get_value(product, "quantity", 0) or 0)
        qty = QLabel(f"{quantity} còn")
        qty.setObjectName("StockQtyLabel")
        qty.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        badge = QLabel(state)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(
            f"background: {bg}; color: {color}; border-radius: 9px; padding: 4px 8px; "
            "font-size: 11px; font-weight: 850;"
        )

        layout.addWidget(dot, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(text_box, 1)
        layout.addWidget(qty)
        layout.addWidget(badge)
        return row

    def _stock_state(self, product) -> tuple[str, str, str]:
        quantity = int(get_value(product, "quantity", 0) or 0)
        minimum = int(get_value(product, "min_quantity", 0) or 0)
        if quantity <= 0:
            return "Hết hàng", "#c81919", "#fff0ed"
        if quantity <= minimum:
            return "Sắp hết", "#a94608", "#ffe9d8"
        return "Ổn", "#16895a", "#d9fae9"

    def _category_name(self, product, category_names: dict[int, str]) -> str:
        category_id = get_value(product, "category_id")
        try:
            key = int(category_id)
        except (TypeError, ValueError):
            return "Chưa phân loại"
        return category_names.get(key, "Chưa phân loại")

    def _inventory_updates_card(
        self,
        products: list[Any],
        category_names: dict[int, str],
    ) -> QFrame:
        card, layout = self._dashboard_card("Cập nhật tồn kho gần đây")
        header, header_layout = self._card_header_shell()
        title = QLabel("Cập nhật tồn kho gần đây")
        title.setObjectName("CardTitle")
        view_all = QPushButton("Xem tất cả  ->")
        view_all.setObjectName("TopIconButton")
        view_all.setFixedHeight(32)
        view_all.clicked.connect(self.open_stock)
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(view_all)
        layout.addWidget(header)

        table = QTableWidget()
        table.setObjectName("InventoryTable")
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels(
            ["MÃ SP", "TÊN SẢN PHẨM", "DANH MỤC", "GIÁ BÁN", "TỒN KHO", "TRẠNG THÁI", "THAO TÁC"]
        )
        table.verticalHeader().setVisible(False)
        table.setShowGrid(True)
        table.setAlternatingRowColors(True)
        table.setWordWrap(False)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        table.horizontalHeader().setMinimumSectionSize(72)
        table.verticalHeader().setDefaultSectionSize(62)
        column_widths = {
            0: 110,
            2: 170,
            3: 120,
            4: 92,
            5: 130,
            6: 112,
        }
        for column, width in column_widths.items():
            table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(column, width)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        table.setMinimumHeight(545)

        rows = products[:8]
        table.setRowCount(len(rows))
        for row_index, product in enumerate(rows):
            values = [
                get_value(product, "product_code"),
                get_value(product, "name"),
                category_names.get(get_value(product, "category_id"), "Chưa phân loại"),
                self._money_short(get_value(product, "price", 0)),
                get_value(product, "quantity", 0),
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(to_display_text(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if column_index == 4 and int(get_value(product, "quantity", 0) or 0) <= 0:
                    item.setForeground(QColor("#c81919"))
                table.setItem(row_index, column_index, item)
            table.setCellWidget(row_index, 5, self._status_badge(product))
            table.setCellWidget(row_index, 6, self._table_action_button())
            table.setRowHeight(row_index, 62)
        layout.addWidget(table, 1)
        return card

    def _quick_actions_card(self) -> QFrame:
        card, layout = self._dashboard_card("Tác vụ nhanh")
        layout.addWidget(self._simple_title("Tác vụ nhanh"))

        grid = QGridLayout()
        grid.setSpacing(12)
        actions = [
            ("Thêm sản phẩm", "product", self.open_products),
            ("Thêm hội viên", "member", self.open_customers),
            ("Nhập kho", "inventory", self.open_stock),
            ("Tạo hóa đơn", "invoices", self.open_sale),
            ("Quét mã hàng", "scan", self.open_products),
            ("Xem báo cáo", "reports", self.open_reports),
        ]
        for index, (label, icon_name, callback) in enumerate(actions):
            button = QPushButton(label)
            button.setObjectName("ActionTile")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(74)
            self._apply_button_icon(button, icon_name, "#5b22df", 17)
            button.clicked.connect(callback)
            grid.addWidget(button, index // 2, index % 2)
        layout.addLayout(grid)
        return card

    def _top_selling_card(
        self,
        products: list[Any],
        category_names: dict[int, str],
    ) -> QFrame:
        card, layout = self._dashboard_card("Bán chạy trong tuần")
        layout.addWidget(self._simple_title("Bán chạy trong tuần"))
        rows = self._top_selling_rows(products, category_names)

        if not rows:
            empty = QLabel("Chưa có dữ liệu bán hàng")
            empty.setStyleSheet("color: #6f6b80;")
            layout.addWidget(empty)
        else:
            for index, row in enumerate(rows[:5], start=1):
                layout.addWidget(self._top_selling_row(index, row))
        layout.addStretch()
        return card

    def _dashboard_card(self, _title: str) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName("DashCard")
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        add_shadow(card)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(14)
        return card, layout

    def _card_header(self, title: str, control: str) -> QWidget:
        header, layout = self._card_header_shell()
        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        layout.addWidget(title_label)
        layout.addStretch()
        control_button = QPushButton(control)
        control_button.setObjectName("TopIconButton")
        control_button.setStyleSheet(
            "QPushButton#TopIconButton { background: #ffffff; border: 1px solid #d8d1ea; "
            "border-radius: 12px; padding: 8px 18px; font-weight: 700; }"
        )
        layout.addWidget(control_button)
        return header

    def _card_header_shell(self) -> tuple[QFrame, QHBoxLayout]:
        header = QFrame()
        header.setObjectName("CardHeaderPill")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(16, 10, 14, 10)
        layout.setSpacing(12)
        return header, layout

    def _simple_title(self, title: str) -> QFrame:
        header, layout = self._card_header_shell()
        label = QLabel(title)
        label.setObjectName("CardTitle")
        layout.addWidget(label)
        layout.addStretch()
        return header

    def _legend_row(self, label: str, value: str, color: str) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        dot = QLabel()
        dot.setFixedSize(10, 10)
        dot.setStyleSheet(f"background: {color}; border-radius: 5px;")
        text = QLabel(label)
        text.setStyleSheet("color: #302d40;")
        percent = QLabel(value)
        percent.setStyleSheet("color: #080b1d;")
        layout.addWidget(dot)
        layout.addWidget(text)
        layout.addStretch()
        layout.addWidget(percent)
        return row

    def _status_badge(self, product) -> QWidget:
        quantity = int(get_value(product, "quantity", 0) or 0)
        minimum = int(get_value(product, "min_quantity", 0) or 0)
        if quantity <= 0:
            text, color, bg = "Hết hàng", "#c81919", "#fff0ed"
        elif quantity <= minimum:
            text, color, bg = "Sắp hết", "#a94608", "#ffe9d8"
        else:
            text, color, bg = "Còn hàng", "#16995d", "#d9fae9"

        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel(text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setMinimumWidth(82)
        badge.setStyleSheet(
            f"background: {bg}; color: {color}; border: 1px solid {bg}; "
            "border-radius: 13px; padding: 5px 12px; font-size: 11px; font-weight: 850;"
        )
        layout.addWidget(badge)
        return wrapper

    def _table_action_button(self) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        button = QPushButton("Chi tiết")
        button.setObjectName("TableActionButton")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFixedHeight(30)
        button.setMinimumWidth(76)
        button.clicked.connect(self.open_products)
        layout.addWidget(button)
        return wrapper

    def _top_selling_row(self, index: int, row: dict[str, Any]) -> QWidget:
        widget = QFrame()
        widget.setObjectName("TopSellingRow")
        widget.setMinimumHeight(58)
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(14)

        rank = QLabel(str(index))
        rank.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rank.setFixedSize(38, 38)
        rank.setStyleSheet(
            "background: #ebe9ff; color: #1a1730; border-radius: 10px; font-weight: 900;"
        )
        if index == 1:
            rank.setStyleSheet(
                "background: #f5dfc9; color: #7b360b; border-radius: 10px; font-weight: 900;"
            )

        text = QVBoxLayout()
        name = QLabel(str(row.get("name", "")))
        name.setStyleSheet("font-weight: 700; color: #0c1022;")
        name.setWordWrap(True)
        category = QLabel(str(row.get("category", "")))
        category.setStyleSheet("color: #383445; font-size: 11px;")
        text.addWidget(name)
        text.addWidget(category)

        qty = QLabel(f"{row.get('quantity', 0)} SL")
        qty.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        qty.setStyleSheet("color: #5c0bdc; font-weight: 900;")
        qty.setMinimumWidth(62)
        layout.addWidget(rank)
        layout.addLayout(text, 1)
        layout.addWidget(qty)
        return widget

    def _build_staff_dashboard(self) -> None:
        self.content_layout.addWidget(
            make_page_header(
                "Bảng điều khiển nhân viên",
                "Màn hình nhanh cho thu ngân: bán hàng, hội viên và cảnh báo kho.",
            )
        )
        self.content_layout.addWidget(
            self._hero_card(
                f"Chào mừng {self._display_name()}!",
                "Sẵn sàng xử lý đơn hàng và tra cứu hội viên khách hàng.",
            )
        )

        metrics = self._metrics()
        grid = QGridLayout()
        grid.setSpacing(14)
        cards = [
            ("Hóa đơn", str(metrics.get("invoice_count", 0)), "Tổng số hóa đơn", "#6d4de6"),
            (
                "Doanh thu",
                self._money(metrics.get("total_revenue", 0)),
                "Tổng doanh thu",
                "#36b37e",
            ),
            (
                "Sắp hết hàng",
                str(metrics.get("low_stock_count", 0)),
                "Cần kiểm tra kho",
                "#ff8b5f",
            ),
        ]
        for index, (title, value, sub, color) in enumerate(cards):
            grid.addWidget(make_card(title, value, sub, color), 0, index)
        self.content_layout.addLayout(grid)

        quick = QWidget()
        quick_layout = QHBoxLayout(quick)
        quick_layout.setContentsMargins(0, 0, 0, 0)
        for text, callback in [
            ("Mở bán hàng", self.open_sale),
            ("Tìm hội viên", self.open_customers),
            ("Xem hóa đơn", self.open_invoices),
        ]:
            button = make_primary_button(text)
            button.clicked.connect(callback)
            quick_layout.addWidget(button)
        self.content_layout.addWidget(wrap_card(quick, "Tác vụ nhanh"))

        self.content_layout.addWidget(self._low_stock_table())
        self.content_layout.addStretch()

    def _low_stock_table(self) -> QFrame:
        response = self.product_controller.get_low_stock_products()
        if response.success:
            rows = response.data or []
        else:
            rows = []
            show_error(self, response.message)

        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        if not rows:
            empty = QLabel("Không có sản phẩm sắp hết hàng.")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setMinimumHeight(170)
            empty.setStyleSheet(
                "background: #fbfaff; color: #6d6878; border: 1px dashed #d9d2ea; "
                "border-radius: 14px; font-size: 13px; font-weight: 650;"
            )
            layout.addWidget(empty)
            return wrap_card(panel, "Sản phẩm sắp hết hàng")

        table = QTableWidget()
        table.setObjectName("InventoryTable")
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["MÃ SP", "TÊN SẢN PHẨM", "TỒN", "TỐI THIỂU"])
        table.verticalHeader().setVisible(False)
        table.setShowGrid(True)
        table.setAlternatingRowColors(True)
        table.setWordWrap(False)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setMinimumHeight(260)

        header = table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for column, width in {0: 140, 2: 110, 3: 130}.items():
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(column, width)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        table.setRowCount(len(rows))
        for row_index, product in enumerate(rows):
            values = [
                get_value(product, "product_code"),
                get_value(product, "name"),
                get_value(product, "quantity"),
                get_value(product, "min_quantity"),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(to_display_text(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                if column == 2:
                    item.setForeground(QColor("#c81919"))
                table.setItem(row_index, column, item)
            table.setRowHeight(row_index, 56)

        layout.addWidget(table)
        return wrap_card(panel, "Sản phẩm sắp hết hàng")

    def _hero_card(self, title: str, subtitle: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("Hero")
        frame.setMinimumHeight(135)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(28, 22, 28, 22)
        text_box = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setObjectName("HeroTitle")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("HeroSub")
        text_box.addWidget(title_label)
        text_box.addWidget(subtitle_label)
        text_box.addStretch()
        icon = QLabel("POS")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("color: #ffffff; font-size: 48px; font-weight: 900;")
        layout.addLayout(text_box, 1)
        layout.addWidget(icon)
        return frame

    def _metrics(self) -> dict[str, Any]:
        response = self.report_controller.get_dashboard_metrics()
        if not response.success:
            show_error(self, response.message)
            return {}
        return response.data or {}

    def _load_products(self) -> list[Any]:
        response = self.product_controller.get_all()
        if not response.success:
            return []
        return response.data or []

    def _load_category_names(self) -> dict[int, str]:
        response = self.category_controller.get_all()
        if not response.success:
            return {}
        categories = response.data or []
        return {
            int(get_value(category, "id")): str(get_value(category, "name"))
            for category in categories
            if get_value(category, "id") is not None
        }

    def _stock_counts(self, products: list[Any]) -> dict[str, int]:
        active = [product for product in products if get_value(product, "status", "active") == "active"]
        in_stock = 0
        low_stock = 0
        out_stock = 0
        for product in active:
            quantity = int(get_value(product, "quantity", 0) or 0)
            minimum = int(get_value(product, "min_quantity", 0) or 0)
            if quantity <= 0:
                out_stock += 1
            elif quantity <= minimum:
                low_stock += 1
            else:
                in_stock += 1
        return {
            "total": len(active),
            "in_stock": in_stock,
            "low_stock": low_stock,
            "out_stock": out_stock,
        }

    def _revenue_rows(self) -> list[dict[str, Any]]:
        response = self.report_controller.get_revenue_by_day()
        if not response.success or response.data is None or getattr(response.data, "empty", True):
            return []
        return response.data.to_dict("records")

    def _revenue_values(self, rows: list[dict[str, Any]]) -> tuple[list[float], list[str]]:
        period_rows = self._period_revenue_rows(rows)
        if not period_rows:
            return [0], [self._period_label()]
        return (
            [self._to_float(row.get("revenue", 0)) for row in period_rows],
            [self._revenue_label(row.get("date")) for row in period_rows],
        )

    def _period_metrics(self, metrics: dict[str, Any], revenue_rows: list[dict[str, Any]]) -> dict[str, Any]:
        period_rows = self._period_revenue_rows(revenue_rows)
        period_metrics = dict(metrics)
        period_metrics["invoice_count"] = sum(int(row.get("invoice_count", 0) or 0) for row in period_rows)
        period_metrics["total_revenue"] = sum(self._to_float(row.get("revenue", 0)) for row in period_rows)
        return period_metrics

    def _period_revenue_rows(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        today = date.today()
        if self.dashboard_period == "today":
            start_date = today
        elif self.dashboard_period == "week":
            start_date = today - timedelta(days=6)
        else:
            start_date = today.replace(day=1)

        filtered = []
        for row in rows:
            row_date = self._as_date(row.get("date"))
            if row_date is None:
                continue
            if start_date <= row_date <= today:
                filtered.append(row)
        return sorted(filtered, key=lambda row: self._as_date(row.get("date")) or date.min)

    def _period_label(self) -> str:
        return dict(PERIOD_OPTIONS).get(self.dashboard_period, "Hôm nay")

    def _period_description(self) -> str:
        descriptions = {
            "today": "hôm nay",
            "week": "trong 7 ngày gần nhất",
            "month": "trong tháng này",
        }
        return descriptions.get(self.dashboard_period, "hôm nay")

    def _period_total_label(self) -> str:
        labels = {
            "today": "Tổng hôm nay",
            "week": "Tổng 7 ngày",
            "month": "Tổng tháng",
        }
        return labels.get(self.dashboard_period, "Tổng")

    def _revenue_card_title(self) -> str:
        titles = {
            "today": "Doanh thu hôm nay",
            "week": "Doanh thu 7 ngày gần nhất",
            "month": "Doanh thu tháng này",
        }
        return titles.get(self.dashboard_period, "Doanh thu")

    def _revenue_label(self, value: Any) -> str:
        row_date = self._as_date(value)
        if row_date is None:
            return "-"
        if self.dashboard_period == "today":
            return "Hôm nay"
        if self.dashboard_period == "week":
            return ["T2", "T3", "T4", "T5", "T6", "T7", "CN"][row_date.weekday()]
        return row_date.strftime("%d/%m")

    def _as_date(self, value: Any) -> date | None:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if hasattr(value, "date"):
            return value.date()
        if isinstance(value, str):
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
                try:
                    return datetime.strptime(value, fmt).date()
                except ValueError:
                    continue
        return None

    def _top_selling_rows(
        self,
        products: list[Any],
        category_names: dict[int, str],
    ) -> list[dict[str, Any]]:
        response = self.report_controller.get_top_selling_products()
        if response.success and response.data is not None and not getattr(response.data, "empty", True):
            rows = []
            for row in response.data.to_dict("records"):
                rows.append(
                    {
                        "name": row.get("product_name", ""),
                        "category": row.get("product_code", ""),
                        "quantity": int(row.get("total_quantity", 0) or 0),
                    }
                )
            return rows

        ranked = sorted(
            products,
            key=lambda product: int(get_value(product, "quantity", 0) or 0),
            reverse=True,
        )
        return [
            {
                "name": get_value(product, "name", ""),
                "category": category_names.get(get_value(product, "category_id"), "Sản phẩm"),
                "quantity": int(get_value(product, "quantity", 0) or 0),
            }
            for product in ranked[:5]
        ]

    def _clear_content(self) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            layout = item.layout()
            if widget:
                widget.deleteLater()
            elif layout:
                self._clear_layout(layout)
        self.current_page_owner = None

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            nested = item.layout()
            if widget:
                widget.deleteLater()
            elif nested:
                self._clear_layout(nested)

    def _navigate(self, menu_name: str, action) -> None:
        self._set_active_nav(menu_name)
        action()

    def _is_admin(self) -> bool:
        return str(get_value(self.user, "role", "")).casefold() == ROLE_ADMIN

    def _role_text(self) -> str:
        return "Quản trị viên" if self._is_admin() else "Nhân viên"

    def _require_admin(self, feature_name: str) -> bool:
        if self._is_admin():
            return True
        show_error(
            self,
            f"Tài khoản nhân viên không có quyền truy cập {feature_name}. "
            "Vui lòng liên hệ quản trị viên nếu cần thay đổi.",
        )
        self._set_active_nav("Tổng quan")
        return False

    def _set_active_nav(self, menu_name: str) -> None:
        for name, button in self.nav_buttons.items():
            is_active = name == menu_name
            button.setChecked(is_active)
            icon_name = button.property("iconName")
            if icon_name:
                self._apply_button_icon(
                    button,
                    str(icon_name),
                    "#5b22df" if is_active else "#6d6680",
                    18,
                )

    def _show_embedded_window(self, menu_name: str, window_cls, *args) -> None:
        self._set_active_nav(menu_name)
        self._clear_content()

        owner = window_cls(*args)
        page = owner.takeCentralWidget()
        if page is None:
            return

        page.setParent(self.content)
        self.current_page_owner = owner
        self.content_layout.addWidget(page)

    def _show_placeholder(self, menu_name: str, title: str, subtitle: str) -> None:
        self._set_active_nav(menu_name)
        self._clear_content()
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(make_page_header(title, subtitle))
        layout.addStretch()
        self.content_layout.addWidget(wrap_card(panel))

    def open_employee(self) -> None:
        if not self._require_admin("quản lý nhân viên"):
            return
        from app.views.employee_window import EmployeeWindow

        self._show_embedded_window("Nhân viên", EmployeeWindow, self.user)

    def open_invoices(self) -> None:
        from app.views.invoice_window import InvoiceWindow

        self._show_embedded_window("Hóa đơn", InvoiceWindow)

    def open_pending_invoices(self) -> None:
        from app.views.pending_invoice_window import PendingInvoiceWindow

        self._show_embedded_window("Hóa đơn chờ", PendingInvoiceWindow)

    def open_help(self) -> None:
        self._show_placeholder(
            "Trợ giúp",
            "Trợ giúp",
            "Dùng thanh điều hướng và tác vụ nhanh để mở các phân hệ POS.",
        )

    def open_categories(self) -> None:
        if not self._require_admin("quản lý danh mục"):
            return
        from app.views.category_window import CategoryWindow

        self._show_embedded_window("Danh mục", CategoryWindow)

    def open_products(self) -> None:
        if not self._require_admin("quản lý sản phẩm"):
            return
        from app.views.product_window import ProductWindow

        self._show_embedded_window("Sản phẩm", ProductWindow)

    def open_stock(self) -> None:
        if not self._require_admin("quản lý tồn kho"):
            return
        from app.views.stock_window import StockWindow

        self._show_embedded_window("Tồn kho", StockWindow)

    def open_sale(self) -> None:
        from app.views.sale_window import SaleWindow

        self._show_embedded_window("Bán hàng", SaleWindow, self.user)

    def open_customers(self) -> None:
        from app.views.customer_window import CustomerWindow

        self._show_embedded_window("Hội viên", CustomerWindow)

    def open_reports(self) -> None:
        if not self._require_admin("báo cáo"):
            return
        from app.views.report_window import ReportWindow

        self._show_embedded_window("Báo cáo", ReportWindow)

    def open_ai(self) -> None:
        if not self._require_admin("AI Assistant"):
            return
        from app.views.ai_assistant_window import AIAssistantWindow

        self._show_embedded_window("AI Assistant", AIAssistantWindow)

    def open_settings(self) -> None:
        if not self._require_admin("cài đặt"):
            return
        from app.views.settings_window import SettingsWindow

        self._show_embedded_window("Cài đặt", SettingsWindow, self.user)

    def _money(self, value) -> str:
        from app.utils.formatters import format_currency_vnd

        return format_currency_vnd(value)

    def _money_short(self, value) -> str:
        amount = self._to_float(value)
        if amount >= 1_000_000_000:
            return f"{amount / 1_000_000_000:.1f} tỷ"
        if amount >= 1_000_000:
            return f"{amount / 1_000_000:.1f} triệu"
        if amount >= 1_000:
            return f"{amount / 1_000:.0f}K VNĐ"
        return f"{amount:.0f} VNĐ"

    def _to_float(self, value) -> float:
        if isinstance(value, Decimal):
            return float(value)
        try:
            return float(value or 0)
        except (TypeError, ValueError):
            return 0.0

    def _format_count(self, value) -> str:
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return "0"

    def _percent(self, count: int, total: int) -> int:
        if total <= 0:
            return 0
        return round((count / total) * 100)

    def _display_name(self) -> str:
        return str(get_value(self.user, "full_name", "") or get_value(self.user, "username", "Admin"))

    def _initials(self) -> str:
        name = self._display_name().strip()
        if not name:
            return "AD"
        parts = [part for part in name.split() if part]
        if len(parts) >= 2:
            return f"{parts[0][0]}{parts[-1][0]}".upper()
        return name[:2].upper()
