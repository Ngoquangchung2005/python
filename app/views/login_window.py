from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.controllers.auth_controller import AuthController
from app.views.ui_helpers import add_shadow, apply_app_style
from config import settings


LOGIN_STYLESHEET = """
QWidget#LoginRoot {
    background: #edf3ff;
    color: #111827;
    font-family: Segoe UI, Arial;
}
QFrame#LoginShell {
    background: #ffffff;
    border: none;
    border-radius: 26px;
}
QFrame#LoginHero {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #5877ed, stop:1 #6f8df7);
    border-radius: 26px;
}
QLabel#LoginHeroTitle {
    color: #ffffff;
    font-size: 32px;
    font-weight: 900;
}
QLabel#LoginHeroSubtitle {
    color: #eef3ff;
    font-size: 14px;
    line-height: 18px;
}
QLabel#LoginBrandPill {
    background: rgba(255,255,255,0.18);
    color: #ffffff;
    border: 1px solid rgba(255,255,255,0.28);
    border-radius: 13px;
    padding: 8px 12px;
    font-weight: 800;
}
QLabel#LoginDecorationText {
    color: rgba(255,255,255,0.75);
    font-size: 18px;
}
QFrame#LoginFormPanel {
    background: #ffffff;
    border-radius: 26px;
}
QLabel#LogoCard {
    background: #f6f8ff;
    color: #5d7dec;
    border-radius: 14px;
    font-size: 28px;
    font-weight: 950;
}
QLabel#LoginTitle {
    color: #222538;
    font-size: 18px;
    font-weight: 850;
}
QLabel#LoginDescription {
    color: #777d90;
    font-size: 12px;
}
QLabel#FieldLabel {
    color: #454b63;
    font-size: 11px;
    font-weight: 700;
}
QLineEdit#LoginInput {
    background: #f8faff;
    border: 1px solid #dde5f5;
    border-radius: 10px;
    padding: 10px 14px;
    color: #252a3d;
    min-height: 26px;
}
QLineEdit#LoginInput:focus {
    border: 1px solid #6788f2;
    background: #ffffff;
}
QCheckBox#RememberCheck {
    color: #6b7285;
    font-size: 11px;
}
QCheckBox#RememberCheck::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #dfe5f2;
    border-radius: 5px;
    background: #f8faff;
}
QCheckBox#RememberCheck::indicator:checked {
    background: #5f7fed;
    border: 1px solid #5f7fed;
}
QPushButton#ForgotButton {
    background: transparent;
    color: #6b83ef;
    border: none;
    padding: 0;
    font-size: 11px;
    font-weight: 650;
}
QPushButton#LoginButton {
    background: #5f7fed;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 12px 14px;
    font-weight: 800;
}
QPushButton#LoginButton:hover {
    background: #516ee0;
}
QLabel#LoginHint {
    color: #858b9e;
    font-size: 11px;
}
QWidget#TransparentPanel, QFrame#TransparentShape {
    background: transparent;
    border: none;
}
"""


class ForgotPasswordDialog(QDialog):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("Quên mật khẩu")
        self.setModal(True)
        self.setMinimumWidth(430)
        self.setStyleSheet(LOGIN_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)

        title = QLabel("Đặt lại mật khẩu")
        title.setObjectName("LoginTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        description = QLabel(
            "Nhập email của tài khoản đăng nhập. Hệ thống sẽ gửi mật khẩu tạm thời về email này."
        )
        description.setObjectName("LoginDescription")
        description.setWordWrap(True)

        self.email_input = QLineEdit()
        self.email_input.setObjectName("LoginInput")
        self.email_input.setPlaceholderText("Nhập email tài khoản")
        self.email_input.returnPressed.connect(self._accept_if_valid)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Hủy")
        cancel.clicked.connect(self.reject)
        send = QPushButton("Gửi mật khẩu")
        send.setObjectName("LoginButton")
        send.clicked.connect(self._accept_if_valid)
        buttons.addWidget(cancel)
        buttons.addWidget(send)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addSpacing(4)
        layout.addWidget(QLabel("Email"))
        layout.addWidget(self.email_input)
        layout.addLayout(buttons)

    def email(self) -> str:
        return self.email_input.text().strip()

    def _accept_if_valid(self) -> None:
        email = self.email()
        if not email:
            QMessageBox.warning(self, "Thiếu email", "Vui lòng nhập email tài khoản.")
            return
        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            QMessageBox.warning(self, "Email không hợp lệ", "Vui lòng nhập đúng định dạng email.")
            return
        self.accept()


class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        settings.ensure_storage_dirs()
        self.auth_controller = AuthController()
        self.dashboard_window = None

        self.setWindowTitle("SuperPOS - Đăng nhập")
        self.resize(1040, 660)
        apply_app_style(self)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("LoginRoot")
        root.setStyleSheet(LOGIN_STYLESHEET)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(46, 40, 46, 40)
        root_layout.setSpacing(0)

        shell = QFrame()
        shell.setObjectName("LoginShell")
        shell.setMinimumSize(920, 560)
        shell_layout = QHBoxLayout(shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)
        add_shadow(shell)

        hero = QFrame()
        hero.setObjectName("LoginHero")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(54, 48, 54, 46)
        hero_layout.setSpacing(16)

        top_decoration = QHBoxLayout()
        top_decoration.setSpacing(12)
        top_decoration.addWidget(self._circle(38, "#ffffff"))
        top_decoration.addWidget(self._capsule(14, 74, "rgba(255,255,255,0.42)"))
        top_decoration.addWidget(self._capsule(14, 106, "rgba(255,255,255,0.34)"))
        top_decoration.addStretch()
        top_decoration.addWidget(self._circle(10, "#8ff2dc"))
        hero_layout.addLayout(top_decoration)
        hero_layout.addStretch(1)

        brand = QLabel("SuperPOS Admin")
        brand.setObjectName("LoginBrandPill")
        brand.setFixedWidth(156)
        title = QLabel("Quản lý siêu thị\nbắt đầu tại đây")
        title.setObjectName("LoginHeroTitle")
        subtitle = QLabel("Theo dõi bán hàng, tồn kho, hội viên và báo cáo trong một màn hình quản trị.")
        subtitle.setObjectName("LoginHeroSubtitle")
        subtitle.setWordWrap(True)

        hero_layout.addWidget(brand)
        hero_layout.addSpacing(18)
        hero_layout.addWidget(title)
        hero_layout.addWidget(subtitle)
        hero_layout.addStretch(2)
        bottom_decoration = QHBoxLayout()
        bottom_decoration.addWidget(self._dot_grid())
        bottom_decoration.addStretch()
        bottom_decoration.addWidget(self._orb_panel())
        hero_layout.addLayout(bottom_decoration)

        form = QFrame()
        form.setObjectName("LoginFormPanel")
        form_layout = QVBoxLayout(form)
        form_layout.setContentsMargins(74, 60, 74, 60)
        form_layout.setSpacing(11)

        logo = QLabel("S")
        logo.setObjectName("LogoCard")
        logo.setFixedSize(60, 60)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        add_shadow(logo)

        form_title = QLabel("Xin chào! Chào mừng trở lại")
        form_title.setObjectName("LoginTitle")
        form_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description = QLabel("Đăng nhập để vào hệ thống quản trị SuperPOS")
        description.setObjectName("LoginDescription")
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.username_input = QLineEdit()
        self.username_input.setObjectName("LoginInput")
        self.username_input.setPlaceholderText("Nhập tài khoản hoặc email")
        self.username_input.returnPressed.connect(self.password_input_focus)
        self.password_input = QLineEdit()
        self.password_input.setObjectName("LoginInput")
        self.password_input.setPlaceholderText("Nhập mật khẩu")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.returnPressed.connect(self._login)

        login_button = QPushButton("Đăng nhập")
        login_button.setObjectName("LoginButton")
        login_button.clicked.connect(self._login)

        remember = QCheckBox("Ghi nhớ tài khoản đăng nhập")
        remember.setObjectName("RememberCheck")
        forgot = QPushButton("Quên mật khẩu?")
        forgot.setObjectName("ForgotButton")
        forgot.clicked.connect(self._show_forgot_password)

        options_row = QHBoxLayout()
        options_row.addWidget(remember)
        options_row.addStretch()
        options_row.addWidget(forgot)

        hint = QLabel("Tài khoản mẫu: admin/admin123 hoặc staff/staff123")
        hint.setObjectName("LoginHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setWordWrap(True)

        form_layout.addStretch()
        form_layout.addWidget(logo, 0, Qt.AlignmentFlag.AlignCenter)
        form_layout.addSpacing(12)
        form_layout.addWidget(form_title)
        form_layout.addWidget(description)
        form_layout.addSpacing(18)
        form_layout.addWidget(self._field_label("Tài khoản"))
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(self._field_label("Mật khẩu"))
        form_layout.addWidget(self.password_input)
        form_layout.addLayout(options_row)
        form_layout.addSpacing(4)
        form_layout.addWidget(login_button)
        form_layout.addSpacing(14)
        form_layout.addWidget(hint)
        form_layout.addStretch()

        shell_layout.addWidget(hero, 5)
        shell_layout.addWidget(form, 5)
        root_layout.addWidget(shell)
        self.setCentralWidget(root)

    def _circle(self, size: int, color: str) -> QFrame:
        circle = QFrame()
        circle.setObjectName("TransparentShape")
        circle.setFixedSize(size, size)
        circle.setStyleSheet(f"background: {color}; border-radius: {size // 2}px;")
        return circle

    def _capsule(self, width: int, height: int, color: str) -> QFrame:
        capsule = QFrame()
        capsule.setObjectName("TransparentShape")
        capsule.setFixedSize(width, height)
        capsule.setStyleSheet(f"background: {color}; border-radius: {width // 2}px;")
        return capsule

    def _dot_grid(self) -> QLabel:
        dots = QLabel(". . . . .\n. . . . .\n. . . . .")
        dots.setObjectName("LoginDecorationText")
        dots.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        return dots

    def _orb_panel(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("TransparentPanel")
        panel.setStyleSheet("background: transparent;")
        panel.setFixedSize(168, 128)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        ring = QFrame()
        ring.setObjectName("TransparentShape")
        ring.setFixedSize(128, 128)
        ring.setStyleSheet(
            "background: transparent; border: 4px solid rgba(255,255,255,0.82);"
            "border-radius: 64px;"
        )
        orb = QFrame(ring)
        orb.setFixedSize(82, 82)
        orb.move(23, 45)
        orb.setStyleSheet(
            "background: qradialgradient(cx:0.5, cy:0.45, radius:0.8, "
            "stop:0 #78edf1, stop:1 #49c4e5); border-radius: 41px;"
        )
        layout.addWidget(ring, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        return panel

    def _field_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("FieldLabel")
        return label

    def password_input_focus(self) -> None:
        self.password_input.setFocus()

    def _show_forgot_password(self) -> None:
        dialog = ForgotPasswordDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        response = self.auth_controller.request_password_reset(dialog.email())
        if response.success:
            QMessageBox.information(
                self,
                "Đã gửi email",
                "Mật khẩu tạm thời đã được gửi về email. Vui lòng đăng nhập và đổi lại mật khẩu mới.",
            )
        else:
            QMessageBox.warning(self, "Không gửi được email", response.message)

    def _login(self) -> None:
        response = self.auth_controller.login(
            self.username_input.text(),
            self.password_input.text(),
        )
        if not response.success:
            QMessageBox.warning(self, "Đăng nhập thất bại", response.message)
            return

        from app.views.dashboard_window import DashboardWindow

        self.dashboard_window = DashboardWindow(response.data)
        self.dashboard_window.logout_requested.connect(self._show_after_logout)
        self.dashboard_window.showMaximized()
        self.password_input.clear()
        self.hide()

    def _show_after_logout(self) -> None:
        dashboard = self.dashboard_window
        self.dashboard_window = None

        self.password_input.clear()
        self.showMaximized()
        self.raise_()
        self.activateWindow()

        if dashboard is not None:
            dashboard.close()
            dashboard.deleteLater()
