import cv2
import numpy as np


def decode_qr(image_bytes: bytes) -> str:

    image_array = np.frombuffer(
        image_bytes,
        np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Invalid image file")

    detector = cv2.QRCodeDetector()

    qr_text, points, _ = detector.detectAndDecode(image)

    if not qr_text:
        raise ValueError("No QR code found in image")

    return qr_text
