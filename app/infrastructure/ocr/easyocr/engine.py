import numpy as np


class EasyOCREngine:
    def __init__(self, languages: list[str] = None, gpu: bool = False):
        import easyocr
        self._reader = easyocr.Reader(languages or ["fr", "en"], gpu=gpu)

    def read(self, image: np.ndarray) -> str:
        results = self._reader.readtext(image, detail=0, paragraph=True)
        return "\n".join(results)
