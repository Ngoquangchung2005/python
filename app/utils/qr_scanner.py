import logging
from typing import Optional

logger = logging.getLogger(__name__)


def scan_code_from_camera(camera_index: int = 0) -> Optional[str]:
    try:
        import cv2
        from pyzbar.pyzbar import decode
    except ImportError:
        return None

    cap = None
    window_name = "Scan barcode/QR - press q to quit"

    try:
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            return None

        while True:
            ok, frame = cap.read()
            if not ok:
                return None

            decoded_codes = decode(frame)
            for code in decoded_codes:
                raw_data = code.data.decode("utf-8", errors="ignore").strip()
                if raw_data:
                    _draw_detection(cv2, frame, code, raw_data)
                    cv2.imshow(window_name, frame)
                    cv2.waitKey(500)
                    return raw_data

            cv2.imshow(window_name, frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                return None
    except (AttributeError, OSError, RuntimeError) as exc:
        logger.warning("Lỗi quét mã từ camera: %s", exc)
        return None
    finally:
        if cap is not None:
            cap.release()
        try:
            cv2.destroyAllWindows()
        except OSError:
            pass


def _draw_detection(cv2, frame, code, text: str) -> None:
    points = code.polygon
    if len(points) >= 4:
        for index, point in enumerate(points):
            next_point = points[(index + 1) % len(points)]
            cv2.line(
                frame,
                (point.x, point.y),
                (next_point.x, next_point.y),
                (0, 255, 0),
                2,
            )

    rect = code.rect
    cv2.putText(
        frame,
        text,
        (rect.left, max(rect.top - 10, 20)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2,
    )
