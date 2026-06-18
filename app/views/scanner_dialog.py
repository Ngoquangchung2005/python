from __future__ import annotations

import logging
from typing import Any, Callable

from PyQt6.QtCore import QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget


logger = logging.getLogger(__name__)

SCANNER_STYLESHEET = """
QDialog {
    background: #f7f5ff;
    color: #111426;
    font-family: Segoe UI, Arial;
}
QLabel#ScannerTitle {
    color: #0b1022;
    font-size: 22px;
    font-weight: 900;
}
QLabel#ScannerPreview {
    background: #080b1d;
    border: 1px solid #d8d1ea;
    border-radius: 12px;
    color: #ffffff;
    font-size: 14px;
    font-weight: 750;
}
QLabel#ScannerStatus {
    color: #4b465d;
    font-size: 13px;
    font-weight: 750;
}
QLineEdit#ScannerManualInput {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 10px;
    padding: 10px 14px;
    color: #302d40;
    font-size: 14px;
}
QLineEdit#ScannerManualInput:focus {
    border: 1px solid #5c0bdc;
}
QComboBox#ScannerCameraSelect {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 10px;
    padding: 8px 12px;
    color: #302d40;
    font-size: 13px;
    min-height: 28px;
}
QComboBox#ScannerModeSelect {
    background: #ffffff;
    border: 1px solid #d8d1ea;
    border-radius: 10px;
    padding: 8px 12px;
    color: #302d40;
    font-size: 13px;
    min-height: 28px;
}
QPushButton#ScannerUseButton {
    background: #5c0bdc;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 850;
}
QPushButton#ScannerUseButton:hover {
    background: #4f0abd;
}
QPushButton#ScannerCancelButton {
    background: #ffffff;
    color: #5c0bdc;
    border: 1px solid #d8cdfa;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 850;
}
QPushButton#ScannerCancelButton:hover {
    background: #f1ebff;
}
"""


CAPTURE_WIDTH = 1280
CAPTURE_HEIGHT = 720
CAPTURE_FPS = 30
FRAME_INTERVAL_MS = 40
DECODE_EVERY_FRAMES = 4
EXHAUSTIVE_DECODE_EVERY_ATTEMPTS = 5
SCAN_CONFIRMATION_COUNT = 2
CONTINUOUS_CLEAR_ATTEMPTS = 4
IGNORED_URL_PREFIXES = ("http://", "https://", "www.")
SCAN_MODE_BARCODE = "barcode"
SCAN_MODE_QR = "qr"


class BarcodeScannerDialog(QDialog):
    code_scanned = pyqtSignal(str)

    def __init__(
        self,
        parent: QWidget | None = None,
        camera_index: int = 0,
        expected_codes: list[str] | set[str] | tuple[str, ...] | None = None,
        continuous_scan: bool = False,
    ):
        super().__init__(parent)
        self.camera_index = camera_index
        self.continuous_scan = continuous_scan
        self.expected_codes = {
            self._normalize_code(str(code))
            for code in (expected_codes or [])
            if str(code or "").strip()
        }
        self.expected_barcode_lengths = {
            len(code)
            for code in self.expected_codes
            if code.isdigit() and len(code) in {12, 13}
        }
        self.scanned_code: str | None = None
        self.cap: Any | None = None
        self.cv2: Any | None = None
        self.decode = None
        self.qr_detector: Any | None = None
        self.barcode_detector: Any | None = None
        self.barcode_symbols: list[Any] = []
        self.qr_symbols: list[Any] = []
        self.scan_mode = SCAN_MODE_BARCODE
        self.frame_count = 0
        self.decode_attempt_count = 0
        self.pending_code: str | None = None
        self.pending_code_count = 0
        self.last_ignored_url: str | None = None
        self.last_unexpected_code: str | None = None
        self.last_accepted_code: str | None = None
        self.clear_attempt_count = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_frame)

        self.setWindowTitle("Quét nhiều sản phẩm" if self.continuous_scan else "Quét mã sản phẩm")
        self.setModal(True)
        self.resize(720, 560)
        self.setStyleSheet(SCANNER_STYLESHEET)
        self._build_ui()
        self._start_camera()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        title_text = "Quét nhiều sản phẩm" if self.continuous_scan else "Quét mã sản phẩm"
        subtitle_text = (
            "Đưa barcode hoặc QR vào khung quét. Sau khi nhận mã, đưa sản phẩm tiếp theo vào khung để quét tiếp."
            if self.continuous_scan
            else "Đưa barcode hoặc QR vào khung quét để hệ thống nhận diện sản phẩm."
        )
        title = QLabel(title_text)
        title.setObjectName("ScannerTitle")
        subtitle = QLabel(subtitle_text)
        subtitle.setObjectName("ScannerStatus")
        subtitle.setWordWrap(True)

        camera_row = QHBoxLayout()
        camera_row.setSpacing(10)
        camera_label = QLabel("Camera")
        camera_label.setObjectName("ScannerStatus")
        self.camera_combo = QComboBox()
        self.camera_combo.setObjectName("ScannerCameraSelect")
        for index in range(5):
            label = f"Camera {index}"
            if index == 0:
                label += " (mặc định)"
            self.camera_combo.addItem(label, index)
        combo_index = self.camera_combo.findData(self.camera_index)
        self.camera_combo.setCurrentIndex(max(combo_index, 0))
        self.camera_combo.currentIndexChanged.connect(self._change_camera)
        camera_row.addWidget(camera_label)
        camera_row.addWidget(self.camera_combo)
        mode_label = QLabel("Loại mã")
        mode_label.setObjectName("ScannerStatus")
        self.mode_combo = QComboBox()
        self.mode_combo.setObjectName("ScannerModeSelect")
        self.mode_combo.addItem("Barcode sọc sản phẩm", SCAN_MODE_BARCODE)
        self.mode_combo.addItem("QR nội bộ", SCAN_MODE_QR)
        self.mode_combo.currentIndexChanged.connect(self._change_scan_mode)
        camera_row.addWidget(mode_label)
        camera_row.addWidget(self.mode_combo)
        camera_row.addStretch()

        self.preview = QLabel("Đang mở camera...")
        self.preview.setObjectName("ScannerPreview")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumSize(640, 380)

        self.status_label = QLabel("Đang khởi động camera")
        self.status_label.setObjectName("ScannerStatus")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setWordWrap(True)

        manual_row = QHBoxLayout()
        manual_row.setSpacing(10)
        self.manual_input = QLineEdit()
        self.manual_input.setObjectName("ScannerManualInput")
        self.manual_input.setPlaceholderText("Nhập mã thủ công nếu camera chưa nhận")
        self.manual_input.returnPressed.connect(self._accept_manual_code)
        use_manual = QPushButton("Dùng mã này")
        use_manual.setObjectName("ScannerUseButton")
        use_manual.clicked.connect(self._accept_manual_code)
        manual_row.addWidget(self.manual_input, 1)
        manual_row.addWidget(use_manual)

        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton("Dừng quét")
        cancel.setObjectName("ScannerCancelButton")
        cancel.clicked.connect(self.reject)
        actions.addWidget(cancel)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(camera_row)
        layout.addWidget(self.preview, 1)
        layout.addWidget(self.status_label)
        layout.addLayout(manual_row)
        layout.addLayout(actions)

    def _start_camera(self) -> None:
        try:
            import cv2
        except ImportError:
            self.preview.setText("Không mở được bộ quét")
            self.status_label.setText("Cần cài đặt opencv-python, pyzbar và cấu hình camera để quét mã.")
            return

        try:
            from pyzbar.pyzbar import ZBarSymbol, decode
        except ImportError:
            ZBarSymbol = None
            decode = None

        self.cv2 = cv2
        self.decode = decode
        self.qr_detector = cv2.QRCodeDetector()
        self.barcode_detector = self._make_barcode_detector(cv2)
        self.barcode_symbols = self._barcode_symbols_for_expected_codes(ZBarSymbol) if ZBarSymbol else []
        self.qr_symbols = [ZBarSymbol.QRCODE] if ZBarSymbol else []
        self.cap = self._open_capture(cv2)
        if not self.cap.isOpened():
            self.preview.setText("Không mở được camera")
            self.status_label.setText(
                f"Không mở được Camera {self.camera_index}. "
                "Nếu dùng điện thoại, hãy bật app webcam trên điện thoại rồi chọn camera khác."
            )
            self._stop_camera()
            return

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAPTURE_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAPTURE_HEIGHT)
        self._set_camera_property(cv2.CAP_PROP_FPS, CAPTURE_FPS)
        self._set_camera_property(cv2.CAP_PROP_BUFFERSIZE, 1)
        self._set_camera_property(cv2.CAP_PROP_AUTOFOCUS, 1)
        self._set_camera_property(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)
        self._set_ready_status()
        self.frame_count = 0
        self.decode_attempt_count = 0
        self.pending_code = None
        self.pending_code_count = 0
        self.timer.start(FRAME_INTERVAL_MS)

    def _open_capture(self, cv2):
        if hasattr(cv2, "CAP_DSHOW"):
            capture = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
            if capture.isOpened():
                return capture
            capture.release()
        return cv2.VideoCapture(self.camera_index)

    def _change_camera(self) -> None:
        if not hasattr(self, "camera_combo"):
            return
        camera_index = self.camera_combo.currentData()
        if camera_index is None or int(camera_index) == self.camera_index:
            return
        self.camera_index = int(camera_index)
        self._stop_camera()
        self.preview.clear()
        self.preview.setText(f"Đang mở Camera {self.camera_index}...")
        self.status_label.setText("Đang đổi camera")
        self._start_camera()

    def _change_scan_mode(self) -> None:
        if not hasattr(self, "mode_combo"):
            return
        mode = self.mode_combo.currentData()
        self.scan_mode = str(mode or SCAN_MODE_BARCODE)
        self.last_ignored_url = None
        self.last_unexpected_code = None
        self.pending_code = None
        self.pending_code_count = 0
        self._set_ready_status()

    def _set_ready_status(self) -> None:
        if self.scan_mode == SCAN_MODE_QR:
            self.status_label.setText("Đưa QR nội bộ vào giữa khung quét")
        else:
            self.status_label.setText("Đưa barcode sọc vào giữa khung ngang")

    def _make_barcode_detector(self, cv2):
        try:
            if hasattr(cv2, "barcode") and hasattr(cv2.barcode, "BarcodeDetector"):
                return cv2.barcode.BarcodeDetector()
            if hasattr(cv2, "barcode_BarcodeDetector"):
                return cv2.barcode_BarcodeDetector()
        except (AttributeError, cv2.error):
            logger.debug("Không tạo được BarcodeDetector OpenCV")
            return None
        return None

    def _barcode_symbols_for_expected_codes(self, zbar_symbol) -> list[Any]:
        lengths = self.expected_barcode_lengths
        symbols = []
        if not lengths or 13 in lengths:
            symbols.append(zbar_symbol.EAN13)
        if not lengths or 12 in lengths:
            symbols.append(zbar_symbol.UPCA)
        return symbols

    def _set_camera_property(self, prop: int, value: float) -> None:
        try:
            if self.cap is not None:
                self.cap.set(prop, value)
        except (AttributeError, OSError):
            pass

    def _update_frame(self) -> None:
        if self.cap is None or self.cv2 is None:
            return

        ok, frame = self.cap.read()
        if not ok:
            self.status_label.setText("Không đọc được hình ảnh từ camera")
            return

        raw_data = None
        decode_attempted = False
        self.frame_count += 1
        if self.frame_count % DECODE_EVERY_FRAMES == 0:
            decode_attempted = True
            self.decode_attempt_count += 1
            exhaustive = self.decode_attempt_count % EXHAUSTIVE_DECODE_EVERY_ATTEMPTS == 0
            self.last_ignored_url = None
            self.last_unexpected_code = None
            raw_data = self._decode_code(frame.copy(), exhaustive)

        self._draw_scan_frame(frame)
        if raw_data:
            self._draw_success(frame, raw_data)
            if self._is_waiting_for_code_clear(raw_data):
                self.status_label.setText(f"Đã quét mã: {raw_data}. Đưa mã ra khỏi khung trước khi quét lại.")
                self._show_frame(frame)
                return
            if not self._confirm_code(raw_data):
                self.status_label.setText(
                    f"Đã thấy mã: {raw_data} "
                    f"({self.pending_code_count}/{SCAN_CONFIRMATION_COUNT})"
                )
                self._show_frame(frame)
                return
            self._handle_scanned_code(raw_data, frame)
            return

        if decode_attempted:
            self._mark_code_clear_attempt()

        if self.last_ignored_url:
            self.status_label.setText("Đã thấy QR link. Hãy đưa barcode sọc vào giữa khung quét.")
        elif self.last_unexpected_code:
            self.status_label.setText(f"Đã thấy mã {self.last_unexpected_code}, nhưng mã này chưa có trong kho.")
        self._show_frame(frame)

    def _handle_scanned_code(self, code: str, frame) -> None:
        self.scanned_code = code
        self.status_label.setText(f"Đã nhận mã: {code}")
        self._show_frame(frame)

        if self.continuous_scan:
            self.code_scanned.emit(code)
            self._remember_accepted_code(code)
            self.pending_code = None
            self.pending_code_count = 0
            self.status_label.setText(f"Đã nhận mã: {code}. Đưa mã tiếp theo vào khung quét.")
            return

        self.timer.stop()
        QTimer.singleShot(350, self.accept)

    def _is_waiting_for_code_clear(self, code: str) -> bool:
        return self.continuous_scan and self.last_accepted_code == code

    def _remember_accepted_code(self, code: str) -> None:
        self.last_accepted_code = code
        self.clear_attempt_count = 0

    def _mark_code_clear_attempt(self) -> None:
        if not self.continuous_scan or self.last_accepted_code is None:
            return
        self.clear_attempt_count += 1
        if self.clear_attempt_count >= CONTINUOUS_CLEAR_ATTEMPTS:
            self.last_accepted_code = None
            self.clear_attempt_count = 0

    def _decode_code(self, frame, exhaustive: bool = False) -> str | None:
        fallback_code = None
        for candidate in self._candidate_images(frame, exhaustive):
            texts = self._decode_with_pyzbar(candidate)

            if self.scan_mode == SCAN_MODE_QR:
                qr_code = self._decode_with_opencv_qr(candidate)
                if qr_code:
                    texts.append(qr_code)

            if self.scan_mode == SCAN_MODE_BARCODE and (exhaustive or self.decode is None):
                barcode_code = self._decode_with_opencv_barcode(candidate)
                if barcode_code:
                    texts.append(barcode_code)

            for text in texts:
                code = self._normalize_code(text)
                if not code:
                    continue
                if self._is_url_code(code):
                    self.last_ignored_url = code
                    continue
                if not self._is_expected_code(code):
                    self.last_unexpected_code = code
                    continue
                if self.scan_mode == SCAN_MODE_QR:
                    return code
                if self._is_supported_barcode(code):
                    return code
                if fallback_code is None:
                    fallback_code = code
        return fallback_code if self.scan_mode == SCAN_MODE_QR else None

    def _confirm_code(self, code: str) -> bool:
        if self.scan_mode == SCAN_MODE_QR:
            return True

        if code != self.pending_code:
            self.pending_code = code
            self.pending_code_count = 1
        else:
            self.pending_code_count += 1
        return self.pending_code_count >= SCAN_CONFIRMATION_COUNT

    def _candidate_images(self, frame, exhaustive: bool = False) -> list[Any]:
        candidates = []
        for region in self._candidate_regions(frame, exhaustive):
            gray = self.cv2.cvtColor(region, self.cv2.COLOR_BGR2GRAY)
            if self.scan_mode == SCAN_MODE_BARCODE:
                candidates.extend(self._barcode_candidate_images(gray, exhaustive))
            else:
                candidates.extend([region, gray])
                candidates.append(self.cv2.resize(gray, None, fx=1.6, fy=1.6, interpolation=self.cv2.INTER_CUBIC))

                if not exhaustive:
                    continue

                candidates.append(self.cv2.resize(gray, None, fx=2.3, fy=2.3, interpolation=self.cv2.INTER_CUBIC))
                candidates.append(self.cv2.equalizeHist(gray))
                blurred = self.cv2.GaussianBlur(gray, (0, 0), 3)
                sharpened = self.cv2.addWeighted(gray, 1.9, blurred, -0.9, 0)
                candidates.append(sharpened)

                threshold = self.cv2.adaptiveThreshold(
                    gray,
                    255,
                    self.cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    self.cv2.THRESH_BINARY,
                    31,
                    2,
                )
                candidates.append(threshold)

                for angle in (-8, 8):
                    candidates.append(self._rotate_image(gray, angle))

        return candidates

    def _candidate_regions(self, frame, exhaustive: bool = False) -> list[Any]:
        scan_rect = self._scan_rect(frame)
        regions = []

        if self.scan_mode == SCAN_MODE_QR:
            for expand in ((1.15, 1.35, 1.65) if exhaustive else (1.15,)):
                region = self._crop_rect(frame, scan_rect, expand)
                if region is not None:
                    regions.append(region)
            if exhaustive:
                regions.append(frame)
            return regions

        rects = [scan_rect]
        if exhaustive:
            left, top, right, bottom = scan_rect
            shift = max(12, (bottom - top) // 4)
            rects.extend(
                [
                    (left, top - shift, right, bottom - shift),
                    (left, top + shift, right, bottom + shift),
                ]
            )

        expands = ((1.08, 0.95), (1.22, 1.05), (1.35, 1.12)) if exhaustive else ((1.12, 1.0),)
        for rect in rects:
            for expand in expands:
                region = self._crop_rect(frame, rect, expand)
                if region is not None:
                    regions.append(region)
        return regions

    def _barcode_candidate_images(self, gray, exhaustive: bool) -> list[Any]:
        candidates = [
            gray,
            self.cv2.resize(gray, None, fx=1.8, fy=1.8, interpolation=self.cv2.INTER_CUBIC),
        ]

        normalized = self.cv2.normalize(gray, None, 0, 255, self.cv2.NORM_MINMAX)
        blurred = self.cv2.GaussianBlur(normalized, (0, 0), 3)
        sharpened = self.cv2.addWeighted(normalized, 2.0, blurred, -1.0, 0)
        candidates.extend([normalized, sharpened])

        if not exhaustive:
            return candidates

        candidates.append(self.cv2.resize(sharpened, None, fx=2.5, fy=2.5, interpolation=self.cv2.INTER_CUBIC))
        candidates.append(self.cv2.equalizeHist(gray))
        _, otsu = self.cv2.threshold(gray, 0, 255, self.cv2.THRESH_BINARY + self.cv2.THRESH_OTSU)
        candidates.append(otsu)
        threshold = self.cv2.adaptiveThreshold(
            gray,
            255,
            self.cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            self.cv2.THRESH_BINARY,
            31,
            2,
        )
        candidates.append(threshold)

        for angle in (-12, -6, 6, 12):
            rotated = self._rotate_image(sharpened, angle)
            candidates.append(rotated)
            candidates.append(self.cv2.resize(rotated, None, fx=1.8, fy=1.8, interpolation=self.cv2.INTER_CUBIC))

        return candidates

    def _decode_with_pyzbar(self, image) -> list[str]:
        if self.decode is None:
            return []

        texts = []
        symbols = self.qr_symbols if self.scan_mode == SCAN_MODE_QR else self.barcode_symbols
        for code in self.decode(image, symbols=symbols or None):
            raw_data = code.data.decode("utf-8", errors="ignore").strip()
            if raw_data:
                texts.append(raw_data)
        return texts

    def _normalize_code(self, text: str) -> str:
        code = (text or "").strip()
        compact = "".join(code.split())
        if compact.isdigit():
            return compact
        return code

    def _is_url_code(self, code: str) -> bool:
        return code.casefold().startswith(IGNORED_URL_PREFIXES)

    def _is_supported_barcode(self, code: str) -> bool:
        if not code.isdigit() or len(code) not in self._allowed_barcode_lengths():
            return False
        return self._has_valid_check_digit(code)

    def _allowed_barcode_lengths(self) -> set[int]:
        return self.expected_barcode_lengths or {12, 13}

    def _is_expected_code(self, code: str) -> bool:
        return not self.expected_codes or code in self.expected_codes

    def _has_valid_check_digit(self, code: str) -> bool:
        digits = [int(char) for char in code]
        if len(digits) == 13:
            odd_sum = sum(digits[index] for index in range(0, 12, 2))
            even_sum = sum(digits[index] for index in range(1, 12, 2))
            check_digit = (10 - ((odd_sum + even_sum * 3) % 10)) % 10
            return check_digit == digits[-1]

        if len(digits) == 12:
            odd_sum = sum(digits[index] for index in range(0, 11, 2))
            even_sum = sum(digits[index] for index in range(1, 11, 2))
            check_digit = (10 - ((odd_sum * 3 + even_sum) % 10)) % 10
            return check_digit == digits[-1]

        return False

    def _decode_with_opencv_qr(self, image) -> str | None:
        if self.qr_detector is None:
            return None
        try:
            result = self.qr_detector.detectAndDecode(image)
        except (AttributeError, RuntimeError):
            return None
        return self._extract_detector_text(result)

    def _decode_with_opencv_barcode(self, image) -> str | None:
        if self.barcode_detector is None:
            return None
        try:
            result = self.barcode_detector.detectAndDecode(image)
        except (AttributeError, RuntimeError):
            return None
        return self._extract_detector_text(result)

    def _extract_detector_text(self, result) -> str | None:
        ignored = {
            "AZTEC",
            "CODABAR",
            "CODE_39",
            "CODE_93",
            "CODE_128",
            "EAN_8",
            "EAN_13",
            "ITF",
            "QR_CODE",
            "UPC_A",
            "UPC_E",
        }

        text_items = []
        if isinstance(result, str):
            text_items.append(result)
        elif isinstance(result, tuple):
            for item in result:
                if isinstance(item, str):
                    text_items.append(item)
                elif isinstance(item, (list, tuple)):
                    text_items.extend(value for value in item if isinstance(value, str))

        for text in text_items:
            text = text.strip()
            if text and text.upper() not in ignored:
                return text
        return None

    def _scan_rect(self, frame) -> tuple[int, int, int, int]:
        height, width = frame.shape[:2]
        if self.scan_mode == SCAN_MODE_QR:
            frame_width = int(width * 0.46)
            frame_height = int(height * 0.46)
        else:
            frame_width = int(width * 0.82)
            frame_height = int(height * 0.24)
        left = (width - frame_width) // 2
        top = (height - frame_height) // 2
        right = left + frame_width
        bottom = top + frame_height
        return left, top, right, bottom

    def _crop_rect(self, frame, rect: tuple[int, int, int, int], expand: float | tuple[float, float]):
        height, width = frame.shape[:2]
        left, top, right, bottom = rect
        if isinstance(expand, tuple):
            expand_x, expand_y = expand
        else:
            expand_x = expand
            expand_y = expand
        center_x = (left + right) // 2
        center_y = (top + bottom) // 2
        crop_width = int((right - left) * expand_x)
        crop_height = int((bottom - top) * expand_y)
        left = max(0, center_x - crop_width // 2)
        top = max(0, center_y - crop_height // 2)
        right = min(width, center_x + crop_width // 2)
        bottom = min(height, center_y + crop_height // 2)
        if right - left < 80 or bottom - top < 80:
            return None
        return frame[top:bottom, left:right]

    def _rotate_image(self, image, angle: float):
        height, width = image.shape[:2]
        center = (width // 2, height // 2)
        matrix = self.cv2.getRotationMatrix2D(center, angle, 1.0)
        return self.cv2.warpAffine(
            image,
            matrix,
            (width, height),
            flags=self.cv2.INTER_CUBIC,
            borderMode=self.cv2.BORDER_REPLICATE,
        )

    def _draw_scan_frame(self, frame) -> None:
        left, top, right, bottom = self._scan_rect(frame)
        frame_width = right - left
        frame_height = bottom - top

        color = (93, 126, 255)
        corner = max(34, min(frame_width, frame_height) // 5)
        thickness = 4

        for start, end in [
            ((left, top), (left + corner, top)),
            ((left, top), (left, top + corner)),
            ((right, top), (right - corner, top)),
            ((right, top), (right, top + corner)),
            ((left, bottom), (left + corner, bottom)),
            ((left, bottom), (left, bottom - corner)),
            ((right, bottom), (right - corner, bottom)),
            ((right, bottom), (right, bottom - corner)),
        ]:
            self.cv2.line(frame, start, end, color, thickness)

        self.cv2.putText(
            frame,
            "Can QR vao khung" if self.scan_mode == SCAN_MODE_QR else "Can barcode soc vao khung",
            (left, max(top - 16, 24)),
            self.cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2,
        )

    def _draw_success(self, frame, text: str) -> None:
        left, top, right, bottom = self._scan_rect(frame)
        self.cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 3)
        self.cv2.putText(
            frame,
            text,
            (left, max(top - 10, 22)),
            self.cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
        )

    def _show_frame(self, frame) -> None:
        rgb_frame = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        height, width, channels = rgb_frame.shape
        image = QImage(
            rgb_frame.data,
            width,
            height,
            channels * width,
            QImage.Format.Format_RGB888,
        ).copy()
        pixmap = QPixmap.fromImage(image).scaled(
            self.preview.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.preview.setPixmap(pixmap)

    def _stop_camera(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def _accept_manual_code(self) -> None:
        code = self.manual_input.text().strip()
        if not code:
            self.status_label.setText("Nhập mã sản phẩm hoặc đưa mã vào khung quét")
            return
        self.scanned_code = code
        if self.continuous_scan:
            normalized_code = self._normalize_code(code)
            self.code_scanned.emit(normalized_code)
            self._remember_accepted_code(normalized_code)
            self.manual_input.clear()
            self.status_label.setText(f"Đã nhận mã: {normalized_code}. Có thể nhập hoặc quét mã tiếp theo.")
            return
        self.accept()

    def accept(self) -> None:
        self._stop_camera()
        super().accept()

    def reject(self) -> None:
        self._stop_camera()
        super().reject()

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt override
        self._stop_camera()
        super().closeEvent(event)


def scan_code_with_dialog(
    parent: QWidget | None = None,
    camera_index: int = 0,
    expected_codes: list[str] | set[str] | tuple[str, ...] | None = None,
) -> str | None:
    dialog = BarcodeScannerDialog(parent, camera_index, expected_codes)
    if dialog.exec() != QDialog.DialogCode.Accepted:
        return None
    return dialog.scanned_code


def scan_codes_with_dialog(
    parent: QWidget | None = None,
    on_code: Callable[[str], None] | None = None,
    camera_index: int = 0,
    expected_codes: list[str] | set[str] | tuple[str, ...] | None = None,
) -> None:
    dialog = BarcodeScannerDialog(
        parent,
        camera_index,
        expected_codes,
        continuous_scan=True,
    )
    if on_code is not None:
        dialog.code_scanned.connect(on_code)
    dialog.exec()
