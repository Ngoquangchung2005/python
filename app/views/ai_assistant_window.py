from __future__ import annotations

from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QTableWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.controllers.ai_controller import AIController
from app.utils.formatters import format_currency_vnd
from app.views.ui_helpers import (
    apply_app_style,
    fill_table,
    get_value,
    make_page_header,
    make_primary_button,
    show_error,
    wrap_card,
)


SAMPLE_QUESTIONS = (
    "Top 10 sản phẩm bán chạy?",
    "Hội viên nào chi tiêu nhiều nhất?",
    "Sản phẩm nào nên nhập thêm?",
)


class AIAssistantWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = AIController()
        self.snapshot: dict[str, Any] = {}

        self.setWindowTitle("AI Assistant")
        self.resize(1120, 720)
        apply_app_style(self)
        self._build_ui()
        self.refresh_snapshot()

    def _build_ui(self) -> None:
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)
        layout.addWidget(
            make_page_header(
                "AI Assistant",
                "Hỏi nhanh dữ liệu bán hàng, hội viên và tồn kho từ MySQL.",
            )
        )

        sample_row = QHBoxLayout()
        sample_row.setSpacing(10)
        for question in SAMPLE_QUESTIONS:
            button = QPushButton(question)
            button.clicked.connect(lambda _checked=False, text=question: self.ask_sample_question(text))
            sample_row.addWidget(button)
        sample_row.addStretch()
        refresh_button = QPushButton("Làm mới dữ liệu")
        refresh_button.clicked.connect(self.refresh_snapshot)
        sample_row.addWidget(refresh_button)
        layout.addLayout(sample_row)

        ask_panel = QWidget()
        ask_layout = QVBoxLayout(ask_panel)
        ask_layout.setContentsMargins(0, 0, 0, 0)
        ask_layout.setSpacing(10)

        self.question_input = QTextEdit()
        self.question_input.setPlaceholderText("Nhập câu hỏi cho AI Assistant")
        self.question_input.setFixedHeight(92)
        ask_layout.addWidget(self.question_input)

        action_row = QHBoxLayout()
        self.status_label = QLabel("Sẵn sàng")
        self.status_label.setStyleSheet("color: #625b72; font-weight: 700;")
        ask_button = make_primary_button("Hỏi AI")
        ask_button.clicked.connect(self.ask_ai)
        action_row.addWidget(self.status_label, 1)
        action_row.addWidget(ask_button)
        ask_layout.addLayout(action_row)
        layout.addWidget(wrap_card(ask_panel, "Câu hỏi"), 0)

        self.answer_box = QTextEdit()
        self.answer_box.setReadOnly(True)
        self.answer_box.setMinimumHeight(190)
        self.answer_box.setPlaceholderText("Câu trả lời từ AI Assistant sẽ hiển thị ở đây.")
        layout.addWidget(wrap_card(self.answer_box, "Trả lời"), 1)

        self.tabs = QTabWidget()
        self.top_products_table = QTableWidget()
        self.top_customers_table = QTableWidget()
        self.restock_table = QTableWidget()
        self.tabs.addTab(self.top_products_table, "Sản phẩm bán chạy")
        self.tabs.addTab(self.top_customers_table, "Hội viên chi tiêu")
        self.tabs.addTab(self.restock_table, "Gợi ý nhập hàng")
        layout.addWidget(wrap_card(self.tabs, "Dữ liệu MySQL đang dùng"), 2)

        self.setCentralWidget(root)

    def ask_sample_question(self, question: str) -> None:
        self.question_input.setPlainText(question)
        self.ask_ai()

    def ask_ai(self) -> None:
        question = self.question_input.toPlainText().strip()
        self.status_label.setText("Đang xử lý dữ liệu...")
        response = self.controller.ask(question)
        if not response.success:
            self.status_label.setText("Không trả lời được")
            show_error(self, response.message)
            return

        data = response.data or {}
        self.snapshot = data.get("context") or self.snapshot
        self.answer_box.setPlainText(str(data.get("answer") or ""))
        model = data.get("model") or "-"
        self.status_label.setText("Trả lời nhanh từ MySQL" if model == "MySQL nhanh" else f"Mô hình: {model}")
        self._fill_snapshot_tables()

    def refresh_snapshot(self) -> None:
        response = self.controller.get_business_snapshot()
        if not response.success:
            show_error(self, response.message)
            return
        self.snapshot = response.data or {}
        self._fill_snapshot_tables()
        self.status_label.setText("Đã làm mới dữ liệu MySQL")

    def _fill_snapshot_tables(self) -> None:
        fill_table(
            self.top_products_table,
            self.snapshot.get("top_products", []),
            [
                ("Mã SP", lambda row: get_value(row, "product_code")),
                ("Tên sản phẩm", lambda row: get_value(row, "product_name")),
                ("Đã bán", lambda row: get_value(row, "sold_quantity")),
                ("Doanh thu", lambda row: format_currency_vnd(get_value(row, "revenue"))),
                ("Tồn", lambda row: get_value(row, "current_quantity")),
                ("Tồn tối thiểu", lambda row: get_value(row, "min_quantity")),
            ],
        )
        fill_table(
            self.top_customers_table,
            self.snapshot.get("top_customers", []),
            [
                ("Hội viên", lambda row: get_value(row, "full_name") or "Không tên"),
                ("SĐT", lambda row: get_value(row, "phone")),
                ("Hạng", lambda row: get_value(row, "rank_level")),
                ("Điểm", lambda row: get_value(row, "points")),
                ("Số đơn", lambda row: get_value(row, "invoice_count")),
                ("Tổng chi", lambda row: format_currency_vnd(get_value(row, "total_spent"))),
                ("Mua gần nhất", lambda row: get_value(row, "last_purchase_at")),
            ],
        )
        fill_table(
            self.restock_table,
            self.snapshot.get("restock_candidates", []),
            [
                ("Mã SP", lambda row: get_value(row, "product_code")),
                ("Tên sản phẩm", lambda row: get_value(row, "product_name")),
                ("Tồn", lambda row: get_value(row, "current_quantity")),
                ("Tồn tối thiểu", lambda row: get_value(row, "min_quantity")),
                ("Bán 30 ngày", lambda row: get_value(row, "sold_recent")),
                ("TB/ngày", lambda row: get_value(row, "average_daily_sales")),
                ("Ngày còn", lambda row: get_value(row, "days_left")),
                ("Nên nhập", lambda row: get_value(row, "suggested_import")),
                ("Lý do", lambda row: get_value(row, "reason")),
            ],
        )

        for table in (self.top_products_table, self.top_customers_table, self.restock_table):
            table.setAlternatingRowColors(True)
            table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            table.verticalHeader().setVisible(False)
            table.horizontalHeader().setStretchLastSection(True)
            table.setTextElideMode(Qt.TextElideMode.ElideRight)
