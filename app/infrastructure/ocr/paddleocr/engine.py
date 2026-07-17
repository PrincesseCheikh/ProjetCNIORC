import numpy as np


class PaddleOCREngine:
    def __init__(self):
        from paddleocr import PaddleOCR
        self._ocr = PaddleOCR(use_angle_cls=True, lang="fr")

    def read(self, image: np.ndarray) -> str:
        import cv2
        if image.ndim == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        results = self._ocr.ocr(image, cls=True)
        if not results or not results[0]:
            return ""
        return "\n".join(line[1][0] for line in results[0])
