import sys

from PyQt6.QtWidgets import QApplication

from app.core.database import Database
from app.services.sepay_webhook_server import start_sepay_webhook_server
from app.views.login_window import LoginWindow
from config.settings import ensure_storage_dirs


def main() -> int:
    ensure_storage_dirs()
    Database.ensure_schema()
    start_sepay_webhook_server()

    app = QApplication(sys.argv)
    app.setApplicationName("Mini Supermarket POS Management System")

    window = LoginWindow()
    window.showMaximized()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
