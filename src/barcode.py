"""Webcam barcode scanning (OpenCV + pyzbar)."""
import time


def scan_barcode(timeout_seconds=60):
    """Open the webcam and return the first barcode seen as text.

    Returns None if there is no camera, the window is closed (press 'q' or Esc),
    or nothing is detected before the timeout. The scanning libraries are imported
    here so the rest of the app still works on machines where they aren't installed.
    """
    try:
        import cv2
        from pyzbar.pyzbar import decode
    except ImportError:
        return None

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None

    started = time.time()
    try:
        while time.time() - started < timeout_seconds:
            ok, frame = cap.read()
            if not ok:
                return None

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            for code in decode(gray):
                try:
                    return code.data.decode("utf-8")
                except UnicodeDecodeError:
                    continue

            cv2.putText(frame, "Show a barcode to the camera  (q / Esc = cancel)", (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.imshow("StoreSync Barcode Scanner", frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                return None
    finally:
        cap.release()
        cv2.destroyAllWindows()
    return None
