import cv2
from pyzbar.pyzbar import decode


def scan_barcode():
    """Scan barcode using webcam and return decoded value"""
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not access camera.")
        return None

    print("Scanning barcode... Press 'q' to quit.")

    try:
        while True:
            ret, frame = cap.read()

            if not ret:
                print("Error: Failed to capture frame.")
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            barcodes = decode(gray)

            for barcode in barcodes:
                try:
                    barcode_data = barcode.data.decode("utf-8")
                    print(f"Barcode Detected: {barcode_data}")

                    return barcode_data

                except Exception as e:
                    print(f"Decode error: {e}")

            cv2.imshow("Barcode Scanner", frame)

            # Exit if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()

    return None