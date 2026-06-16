from __future__ import annotations

from PyQt6.QtCore import QObject, QSize, QThread, Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.controllers.ai_controller import AIController
from app.views.ui_helpers import add_shadow
from config import settings


SAMPLE_QUESTIONS = (
    "Top 10 sản phẩm bán chạy?",
    "Hội viên nào chi tiêu nhiều nhất?",
    "Sản phẩm nào nên nhập thêm?",
)


AI_BUBBLE_STYLESHEET = """
QFrame#AIAssistantPanel {
    background: #ffffff;
    border: 1px solid #ded8ef;
    border-radius: 14px;
}
QLabel#AIChatTitle {
    color: #101322;
    font-size: 15px;
    font-weight: 900;
}
QLabel#AIChatStatus {
    color: #665f77;
    font-size: 12px;
    font-weight: 700;
}
QTextEdit#AIChatHistory {
    background: #fbfaff;
    border: 1px solid #ece7f8;
    border-radius: 10px;
    padding: 10px;
    color: #171426;
    font-size: 13px;
}
QTextEdit#AIChatInput {
    background: #ffffff;
    border: 1px solid #ded8ef;
    border-radius: 10px;
    padding: 8px;
    color: #171426;
    font-size: 13px;
}
QTextEdit#AIChatInput:focus {
    border: 1px solid #5c0bdc;
}
QPushButton#AISampleButton {
    background: #f4f1ff;
    color: #3d3654;
    border: 1px solid #e2daf7;
    border-radius: 8px;
    padding: 7px 10px;
    text-align: left;
    font-weight: 750;
}
QPushButton#AISampleButton:hover {
    background: #eee7ff;
    color: #5c0bdc;
}
QPushButton#AISendButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 9px 14px;
    font-weight: 850;
}
QPushButton#AISendButton:disabled {
    background: #c8bedf;
}
QPushButton#AISendButton:hover {
    background: #4f0abd;
}
QPushButton#AIChatBubbleButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 29px;
    font-size: 17px;
    font-weight: 950;
}
QPushButton#AIChatBubbleButton:hover {
    background: #4f0abd;
}
QToolButton#AIChatCloseButton {
    background: #f3effb;
    color: #5c0bdc;
    border: none;
    border-radius: 15px;
    font-weight: 900;
}
QToolButton#AIChatCloseButton:hover {
    background: #e8defb;
}
"""


class AIAskWorker(QObject):
    finished = pyqtSignal(object)

    def __init__(self, question: str):
        super().__init__()
        self.question = question

    def run(self) -> None:
        response = AIController().ask(self.question)
        self.finished.emit(response)


class AIAssistantBubble(QObject):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.parent_widget = parent
        self.ask_thread: QThread | None = None
        self.ask_worker: AIAskWorker | None = None

        self.panel = QFrame(parent)
        self.panel.setObjectName("AIAssistantPanel")
        self.panel.setStyleSheet(AI_BUBBLE_STYLESHEET)
        self.panel.setFixedSize(420, 540)
        self.panel.hide()
        add_shadow(self.panel)

        self.button = QPushButton(parent)
        self.button.setObjectName("AIChatBubbleButton")
        self.button.setStyleSheet(AI_BUBBLE_STYLESHEET)
        self.button.setFixedSize(58, 58)
        self.button.setIcon(QIcon(str(settings.BASE_DIR / "app" / "assets" / "icons" / "ai.svg")))
        self.button.setIconSize(QSize(28, 28))
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.clicked.connect(self.toggle_panel)
        add_shadow(self.button)

        self._build_panel()
        self.reposition()

    def _build_panel(self) -> None:
        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(14, 13, 14, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(1)
        title = QLabel("AI Assistant")
        title.setObjectName("AIChatTitle")
        self.status_label = QLabel("Hỏi nhanh dữ liệu MySQL")
        self.status_label.setObjectName("AIChatStatus")
        title_box.addWidget(title)
        title_box.addWidget(self.status_label)

        close = QToolButton()
        close.setObjectName("AIChatCloseButton")
        close.setText("x")
        close.setFixedSize(QSize(30, 30))
        close.clicked.connect(self.panel.hide)
        header.addLayout(title_box, 1)
        header.addWidget(close)
        layout.addLayout(header)

        self.history = QTextEdit()
        self.history.setObjectName("AIChatHistory")
        self.history.setReadOnly(True)
        self.history.setMinimumHeight(210)
        self.history.setPlaceholderText("Bạn có thể hỏi top sản phẩm, hội viên chi tiêu nhiều nhất hoặc gợi ý nhập hàng.")
        layout.addWidget(self.history, 1)

        sample_box = QVBoxLayout()
        sample_box.setSpacing(6)
        for question in SAMPLE_QUESTIONS:
            sample = QPushButton(question)
            sample.setObjectName("AISampleButton")
            sample.setCursor(Qt.CursorShape.PointingHandCursor)
            sample.clicked.connect(lambda _checked=False, text=question: self.ask(text))
            sample_box.addWidget(sample)
        layout.addLayout(sample_box)

        self.input = QTextEdit()
        self.input.setObjectName("AIChatInput")
        self.input.setPlaceholderText("Nhập câu hỏi...")
        self.input.setFixedHeight(74)
        layout.addWidget(self.input)

        action = QHBoxLayout()
        action.addStretch()
        self.send_button = QPushButton("Gửi")
        self.send_button.setObjectName("AISendButton")
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.clicked.connect(self.ask_from_input)
        action.addWidget(self.send_button)
        layout.addLayout(action)

    def toggle_panel(self) -> None:
        if self.panel.isVisible():
            self.panel.hide()
            return
        self.panel.show()
        self.reposition()
        self.panel.raise_()
        self.input.setFocus()

    def ask_from_input(self) -> None:
        self.ask(self.input.toPlainText().strip())

    def ask(self, question: str) -> None:
        question = (question or "").strip()
        if not question:
            self.status_label.setText("Nhập câu hỏi trước khi gửi")
            return
        if self.ask_thread is not None:
            self.status_label.setText("AI đang trả lời câu hỏi trước đó")
            return

        self.panel.show()
        self.reposition()
        self._append_message("Bạn", question)
        self.input.clear()
        self.status_label.setText("Đang xử lý dữ liệu...")
        self.send_button.setEnabled(False)

        self.ask_thread = QThread()
        self.ask_worker = AIAskWorker(question)
        self.ask_worker.moveToThread(self.ask_thread)
        self.ask_thread.started.connect(self.ask_worker.run)
        self.ask_worker.finished.connect(self._handle_response)
        self.ask_worker.finished.connect(self.ask_thread.quit)
        self.ask_worker.finished.connect(self.ask_worker.deleteLater)
        self.ask_thread.finished.connect(self.ask_thread.deleteLater)
        self.ask_thread.finished.connect(self._clear_worker)
        self.ask_thread.start()

    def _handle_response(self, response) -> None:
        self.send_button.setEnabled(True)
        if not response.success:
            self.status_label.setText("Không trả lời được")
            self._append_message("AI", response.message or "Không thể lấy câu trả lời.")
            return

        data = response.data or {}
        answer = str(data.get("answer") or "").strip()
        model = data.get("model") or "-"
        if model == "MySQL nhanh":
            self.status_label.setText("Trả lời nhanh từ MySQL")
        else:
            self.status_label.setText(f"Mô hình: {model}")
        self._append_message("AI", answer or "Không có nội dung trả lời.")

    def _clear_worker(self) -> None:
        self.ask_thread = None
        self.ask_worker = None

    def _append_message(self, sender: str, message: str) -> None:
        clean_message = (message or "").strip()
        if not clean_message:
            return
        current = self.history.toPlainText().strip()
        block = f"{sender}:\n{clean_message}"
        self.history.setPlainText(f"{current}\n\n{block}" if current else block)
        self.history.verticalScrollBar().setValue(self.history.verticalScrollBar().maximum())

    def reposition(self) -> None:
        parent_size = self.parent_widget.size()
        margin = 24
        button_size = self.button.width()
        button_x = max(margin, parent_size.width() - button_size - margin)
        button_y = max(margin, parent_size.height() - button_size - margin)
        self.button.move(button_x, button_y)

        panel_width = min(420, max(320, parent_size.width() - margin * 2))
        panel_height = min(540, max(360, parent_size.height() - button_size - margin * 3))
        self.panel.setFixedSize(panel_width, panel_height)
        panel_x = max(margin, parent_size.width() - panel_width - margin)
        panel_y = max(margin, button_y - panel_height - 12)
        self.panel.move(panel_x, panel_y)
        self.panel.raise_()
        self.button.raise_()
