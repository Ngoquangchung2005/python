from __future__ import annotations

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

from app.controllers.employee_controller import EmployeeController
from app.core.constants import ROLE_ADMIN, ROLE_STAFF
from app.views.ui_helpers import add_shadow, apply_app_style, get_value, show_response


ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


EMPLOYEE_STYLESHEET = """
QWidget#EmployeeRoot {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#EmployeeTitle {
    color: #0b1022;
    font-size: 32px;
    font-weight: 900;
}
QLabel#EmployeeSubtitle {
    color: #373447;
    font-size: 14px;
}
QFrame#EmployeePanel {
    background: #ffffff;
    border: 1px solid #ece7f8;
    border-radius: 18px;
}
QFrame#EmployeeMetricStrip {
    background: #ffffff;
    border: 1px solid #ebe7f3;
    border-radius: 18px;
}
QFrame#EmployeeMetricItem {
    background: transparent;
    border: none;
    border-radius: 14px;
}
QFrame#EmployeeMetricDivider {
    background: #ece8f4;
    border: none;
}
QFrame#EmployeeToolbar {
    background: #fbfaff;
    border: 1px solid #ede8f6;
    border-radius: 16px;
}
QLabel#PanelTitle {
    color: #090b1c;
    font-size: 20px;
    font-weight: 850;
}
QLineEdit#EmployeeSearch, QLineEdit#EmployeeInput, QComboBox#EmployeeFilter {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 14px;
    padding: 11px 14px;
    color: #333143;
    font-size: 14px;
}
QLineEdit#EmployeeSearch:focus, QLineEdit#EmployeeInput:focus, QComboBox#EmployeeFilter:focus {
    border: 1px solid #7d55f0;
    background: #ffffff;
}
QComboBox#EmployeeFilter {
    padding-right: 30px;
}
QComboBox#EmployeeFilter::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border: none;
    border-top-right-radius: 14px;
    border-bottom-right-radius: 14px;
}
QComboBox#EmployeeFilter::down-arrow {
    image: none;
    width: 0;
    height: 0;
}
QPushButton#EmployeePrimaryButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 850;
}
QPushButton#EmployeePrimaryButton:hover {
    background: #4f0abd;
}
QPushButton#EmployeeOutlineButton {
    background: #ffffff;
    color: #19162b;
    border: 1px solid #cfc6df;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 800;
}
QPushButton#EmployeeOutlineButton:hover {
    background: #f5f1ff;
    border-color: #cbbdf5;
    color: #5c0bdc;
}
QPushButton#EmployeeDangerButton {
    background: #fff0ed;
    color: #bd3500;
    border: 1px solid #f3c3b7;
    border-radius: 12px;
    padding: 9px 14px;
    font-weight: 800;
}
QPushButton#EmployeeDangerButton:hover {
    background: #ffe2dc;
}
QPushButton#EmployeeEditButton {
    background: #f0ebff;
    color: #5c0bdc;
    border: none;
    border-radius: 10px;
    padding: 7px 12px;
    font-weight: 850;
}
QPushButton#EmployeeEditButton:hover {
    background: #e6ddff;
}
QTableWidget#EmployeeTable {
    background: #ffffff;
    border: 1px solid #e7e2f0;
    border-radius: 14px;
    gridline-color: #ece8f5;
    selection-background-color: #efe8ff;
    alternate-background-color: #fbfaff;
    color: #101326;
}
QTableWidget#EmployeeTable::item {
    padding: 10px 12px;
    border-bottom: 1px solid #f0edf6;
}
QTableWidget#EmployeeTable::item:selected {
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
"""


class EmployeeFormDialog(QDialog):
    def __init__(self, parent: QWidget, title: str, user: Any | None = None):
        super().__init__(parent)
        self.user = user
        self.is_edit = user is not None
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setStyleSheet(EMPLOYEE_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(14)

        title_label = QLabel(title)
        title_label.setObjectName("PanelTitle")
        layout.addWidget(title_label)

        self.username_input = QLineEdit()
        self.username_input.setObjectName("EmployeeInput")
        self.username_input.setPlaceholderText("Ví dụ: staff01")

        self.full_name_input = QLineEdit()
        self.full_name_input.setObjectName("EmployeeInput")
        self.full_name_input.setPlaceholderText("Họ tên nhân viên")

        self.email_input = QLineEdit()
        self.email_input.setObjectName("EmployeeInput")
        self.email_input.setPlaceholderText("Email nhận mật khẩu khi quên")

        self.role_combo = QComboBox()
        self.role_combo.setObjectName("EmployeeFilter")
        self.role_combo.addItem("Nhân viên", ROLE_STAFF)
        self.role_combo.addItem("Quản trị viên", ROLE_ADMIN)

        self.password_input = QLineEdit()
        self.password_input.setObjectName("EmployeeInput")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Để trống nếu không đổi" if self.is_edit else "Mật khẩu đăng nhập")

        self.confirm_input = QLineEdit()
        self.confirm_input.setObjectName("EmployeeInput")
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_input.setPlaceholderText("Nhập lại mật khẩu")

        if self.is_edit:
            self._load_user(user)

        for label_text, widget in [
            ("Email", self.email_input),
            ("Tên đăng nhập *", self.username_input),
            ("Họ tên *", self.full_name_input),
            ("Vai trò", self.role_combo),
            ("Mật khẩu" + (" mới" if self.is_edit else " *"), self.password_input),
            ("Xác nhận mật khẩu", self.confirm_input),
        ]:
            label = QLabel(label_text)
            label.setStyleSheet("font-weight: 850; color: #2f2b40;")
            layout.addWidget(label)
            layout.addWidget(widget)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Hủy")
        cancel.setObjectName("EmployeeOutlineButton")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Lưu tài khoản")
        save.setObjectName("EmployeePrimaryButton")
        save.clicked.connect(self._accept_if_valid)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def form_data(self) -> dict[str, Any]:
        return {
            "username": self.username_input.text().strip(),
            "full_name": self.full_name_input.text().strip(),
            "email": self.email_input.text().strip(),
            "role": self.role_combo.currentData(),
            "password": self.password_input.text(),
        }

    def _load_user(self, user: Any) -> None:
        self.username_input.setText(str(get_value(user, "username", "")))
        self.username_input.setEnabled(False)
        self.full_name_input.setText(str(get_value(user, "full_name", "") or ""))
        self.email_input.setText(str(get_value(user, "email", "") or ""))
        index = self.role_combo.findData(get_value(user, "role", ROLE_STAFF))
        self.role_combo.setCurrentIndex(max(index, 0))

    def _accept_if_valid(self) -> None:
        username = self.username_input.text().strip()
        full_name = self.full_name_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        confirm = self.confirm_input.text()

        if not username or not full_name:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập tên đăng nhập và họ tên.")
            return
        if email and ("@" not in email or "." not in email.rsplit("@", 1)[-1]):
            QMessageBox.warning(self, "Email không hợp lệ", "Vui lòng nhập đúng định dạng email.")
            return
        if not self.is_edit and not password:
            QMessageBox.warning(self, "Thiếu mật khẩu", "Vui lòng nhập mật khẩu cho tài khoản mới.")
            return
        if password and password != confirm:
            QMessageBox.warning(self, "Mật khẩu không khớp", "Mật khẩu xác nhận chưa trùng khớp.")
            return
        self.accept()


class EmployeeWindow(QMainWindow):
    def __init__(self, current_user: Any | None = None):
        super().__init__()
        self.current_user = current_user
        self.controller = EmployeeController()
        self.users: list[Any] = []
        self.filtered_users: list[Any] = []
        self.metric_value_labels: dict[str, QLabel] = {}

        self.setWindowTitle("Quản lý nhân viên")
        self.resize(1180, 760)
        apply_app_style(self)
        self.setStyleSheet(self.styleSheet() + EMPLOYEE_STYLESHEET)
        if not self._has_admin_access():
            self._build_access_denied()
            return
        self._build_ui()
        self.refresh_data()

    def _has_admin_access(self) -> bool:
        return str(get_value(self.current_user, "role", "")).casefold() == ROLE_ADMIN

    def _build_access_denied(self) -> None:
        root = QWidget()
        root.setObjectName("EmployeeRoot")
        root.setStyleSheet(EMPLOYEE_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 26, 28, 28)
        layout.setSpacing(10)

        title = QLabel("Không có quyền truy cập")
        title.setObjectName("EmployeeTitle")
        subtitle = QLabel("Chỉ quản trị viên được mở màn quản lý tài khoản nhân viên.")
        subtitle.setObjectName("EmployeeSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()
        self.setCentralWidget(root)

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("EmployeeRoot")
        root.setStyleSheet(EMPLOYEE_STYLESHEET)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(22)

        layout.addWidget(self._header())
        layout.addWidget(self._metrics_row())
        layout.addWidget(self._toolbar())
        layout.addWidget(self._table_panel(), 1)
        self.setCentralWidget(root)

    def _header(self) -> QWidget:
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        title = QLabel("Quản lý tài khoản nhân viên")
        title.setObjectName("EmployeeTitle")
        subtitle = QLabel("Tạo, chỉnh sửa và phân quyền tài khoản đăng nhập cho nhân viên siêu thị.")
        subtitle.setObjectName("EmployeeSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        return wrapper

    def _metrics_row(self) -> QWidget:
        wrapper = QFrame()
        wrapper.setObjectName("EmployeeMetricStrip")
        wrapper.setMinimumHeight(112)
        wrapper.setMaximumHeight(122)
        wrapper.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        add_shadow(wrapper)

        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(0)
        cards = [
            ("total", "TỔNG TÀI KHOẢN", "0", "employee", "#5c0bdc", "#efe5ff"),
            ("admin", "QUẢN TRỊ VIÊN", "0", "settings", "#b34d00", "#ffe7db"),
            ("staff", "NHÂN VIÊN", "0", "member", "#087d55", "#d8fae8"),
            ("latest", "MỚI NHẤT", "-", "plus", "#4d5679", "#e3e7ff"),
        ]
        for index, (key, title, value, icon, accent, fill) in enumerate(cards):
            layout.addWidget(self._metric_item(key, title, value, icon, accent, fill), 1)
            if index < len(cards) - 1:
                divider = QFrame()
                divider.setObjectName("EmployeeMetricDivider")
                divider.setFixedWidth(1)
                divider.setFixedHeight(58)
                layout.addWidget(divider, 0, Qt.AlignmentFlag.AlignVCenter)
        return wrapper

    def _metric_item(self, key: str, title: str, value: str, icon: str, accent: str, fill: str) -> QFrame:
        item = QFrame()
        item.setObjectName("EmployeeMetricItem")
        item.setMinimumHeight(90)
        layout = QHBoxLayout(item)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        icon_label = QLabel()
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFixedSize(34, 34)
        icon_label.setStyleSheet(f"background: {fill}; color: {accent}; border-radius: 17px; font-weight: 950;")
        metric_icon = self._make_icon(icon, accent, 17)
        if metric_icon.isNull():
            icon_label.setText(title[:1])
        else:
            icon_label.setPixmap(metric_icon.pixmap(QSize(17, 17)))

        text_box = QVBoxLayout()
        text_box.setSpacing(5)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 10px; font-weight: 850; color: #5f596f;")
        value_label = QLabel(value)
        value_label.setWordWrap(True)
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

    def _toolbar(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("EmployeeToolbar")
        add_shadow(panel)
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("EmployeeSearch")
        self.search_input.setPlaceholderText("Tìm theo tài khoản hoặc họ tên...")
        self.search_input.setMinimumHeight(44)
        search_icon = ICON_DIR / "search.svg"
        if search_icon.exists():
            self.search_input.addAction(QIcon(str(search_icon)), QLineEdit.ActionPosition.LeadingPosition)
        self.search_input.textChanged.connect(self.apply_filters)

        self.role_filter = QComboBox()
        self.role_filter.setObjectName("EmployeeFilter")
        self.role_filter.addItem("Tất cả vai trò", None)
        self.role_filter.addItem("Quản trị viên", ROLE_ADMIN)
        self.role_filter.addItem("Nhân viên", ROLE_STAFF)
        self.role_filter.setMinimumHeight(44)
        self.role_filter.setFixedWidth(180)
        self.role_filter.currentIndexChanged.connect(self.apply_filters)

        refresh = QPushButton("Làm mới")
        refresh.setObjectName("EmployeeOutlineButton")
        refresh.setMinimumHeight(44)
        refresh.setFixedWidth(116)
        refresh.clicked.connect(self.refresh_data)

        add = QPushButton("+  Thêm tài khoản")
        add.setObjectName("EmployeePrimaryButton")
        add.setMinimumHeight(44)
        add.setFixedWidth(166)
        add.clicked.connect(self.open_create_dialog)

        layout.addWidget(self.search_input, 1)
        layout.addWidget(self.role_filter)
        layout.addWidget(refresh)
        layout.addWidget(add)
        return panel

    def _table_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("EmployeePanel")
        add_shadow(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 22, 24, 18)
        title = QLabel("Danh sách tài khoản")
        title.setObjectName("PanelTitle")
        self.entries_label = QLabel("Hiển thị 0 tài khoản")
        self.entries_label.setStyleSheet("color: #5d566c; font-weight: 750;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.entries_label)
        layout.addWidget(header)

        self.table = QTableWidget()
        self.table.setObjectName("EmployeeTable")
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "TÀI KHOẢN", "HỌ TÊN", "EMAIL", "VAI TRÒ", "NGÀY TẠO", "THAO TÁC"])
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        header_view = self.table.horizontalHeader()
        header_view.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for column, width in {0: 80, 1: 160, 3: 220, 4: 140, 5: 150, 6: 170}.items():
            header_view.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setMinimumHeight(480)
        layout.addWidget(self.table, 1)
        return panel

    def refresh_data(self) -> None:
        response = self.controller.get_all()
        if not show_response(self, response):
            return
        self.users = response.data or []
        self.apply_filters()
        self._refresh_metrics()

    def apply_filters(self) -> None:
        keyword = self.search_input.text().strip().casefold() if hasattr(self, "search_input") else ""
        role = self.role_filter.currentData() if hasattr(self, "role_filter") else None
        rows = []
        for user in self.users:
            haystack = " ".join(
                [
                    str(get_value(user, "username", "")),
                    str(get_value(user, "full_name", "")),
                    str(get_value(user, "email", "")),
                ]
            ).casefold()
            if keyword and keyword not in haystack:
                continue
            if role is not None and get_value(user, "role") != role:
                continue
            rows.append(user)
        self.filtered_users = rows
        self._fill_table()
        self.entries_label.setText(f"Hiển thị {len(rows)} / {len(self.users)} tài khoản")

    def open_create_dialog(self) -> None:
        dialog = EmployeeFormDialog(self, "Thêm tài khoản nhân viên")
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        data = dialog.form_data()
        response = self.controller.create(
            data["username"],
            data["password"],
            data["full_name"],
            data["role"],
            data["email"],
        )
        if show_response(self, response):
            self.refresh_data()

    def open_edit_dialog(self, user: Any) -> None:
        user_id = get_value(user, "id")
        if user_id is None:
            return
        dialog = EmployeeFormDialog(self, "Chỉnh sửa tài khoản", user)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        data = dialog.form_data()
        response = self.controller.update(
            int(user_id),
            data["full_name"],
            data["role"],
            data["password"],
            data["email"],
        )
        if show_response(self, response):
            self.refresh_data()

    def delete_user(self, user: Any) -> None:
        user_id = get_value(user, "id")
        if user_id is None:
            return
        current_user_id = get_value(self.current_user, "id")
        if current_user_id is not None and int(user_id) == int(current_user_id):
            QMessageBox.warning(self, "Không thể xóa", "Bạn không thể xóa tài khoản đang đăng nhập.")
            return
        answer = QMessageBox.question(
            self,
            "Xóa tài khoản",
            f"Bạn chắc chắn muốn xóa tài khoản {get_value(user, 'username', '')}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        response = self.controller.delete(int(user_id), int(current_user_id) if current_user_id is not None else None)
        if show_response(self, response):
            self.refresh_data()

    def _fill_table(self) -> None:
        self.table.setRowCount(len(self.filtered_users))
        for row_index, user in enumerate(self.filtered_users):
            values = [
                f"#{int(get_value(user, 'id') or row_index + 1):02d}",
                str(get_value(user, "username", "")),
                str(get_value(user, "full_name", "")),
                str(get_value(user, "email", "") or ""),
                "",
                self._date_text(get_value(user, "created_at")),
                "",
            ]
            for column, value in enumerate(values):
                if column == 4:
                    self.table.setCellWidget(row_index, column, self._role_badge(get_value(user, "role")))
                elif column == 6:
                    self.table.setCellWidget(row_index, column, self._actions_cell(user))
                else:
                    item = QTableWidgetItem(value)
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(row_index, column, item)
            self.table.setRowHeight(row_index, 66)

    def _role_badge(self, role: str) -> QWidget:
        text, color, bg = (
            ("Quản trị", "#a94608", "#ffe9d8") if role == ROLE_ADMIN else ("Nhân viên", "#087d55", "#d8fae8")
        )
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel(text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedSize(96, 30)
        badge.setStyleSheet(
            f"background: {bg}; color: {color}; border: 1px solid {bg}; "
            "border-radius: 15px; padding: 0px 14px; font-size: 11px; font-weight: 900;"
        )
        layout.addWidget(badge)
        return wrapper

    def _actions_cell(self, user: Any) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        edit = QPushButton("Sửa")
        edit.setObjectName("EmployeeEditButton")
        edit.clicked.connect(lambda _checked=False, item=user: self.open_edit_dialog(item))
        delete = QPushButton("Xóa")
        delete.setObjectName("EmployeeDangerButton")
        delete.clicked.connect(lambda _checked=False, item=user: self.delete_user(item))
        layout.addWidget(edit)
        layout.addWidget(delete)
        return wrapper

    def _refresh_metrics(self) -> None:
        total = len(self.users)
        admins = sum(1 for user in self.users if get_value(user, "role") == ROLE_ADMIN)
        staff = sum(1 for user in self.users if get_value(user, "role") == ROLE_STAFF)
        latest = str(get_value(self.users[0], "username", "-")) if self.users else "-"
        self.metric_value_labels["total"].setText(str(total))
        self.metric_value_labels["admin"].setText(str(admins))
        self.metric_value_labels["staff"].setText(str(staff))
        self.metric_value_labels["latest"].setText(latest[:18] + ("..." if len(latest) > 18 else ""))

    def _date_text(self, value: Any) -> str:
        if hasattr(value, "strftime"):
            return value.strftime("%d/%m/%Y")
        return str(value or "-")
