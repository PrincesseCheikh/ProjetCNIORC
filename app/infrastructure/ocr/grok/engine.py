import base64
import os
import cv2
import numpy as np

MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"


class GrokEngine:
    def __init__(self):
        from openai import OpenAI
        self._client = OpenAI(
            api_key=os.environ["GROQ_API_KEY"],
            base_url="https://api.groq.com/openai/v1",
        )

    def read(self, image: np.ndarray) -> str:
        if image.ndim == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        _, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])
        b64 = base64.b64encode(buf.tobytes()).decode()

        response = self._client.chat.completions.create(
            model=MODEL,
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                    },
                    {
                        "type": "text",
                        "text": "Transcris exactement tout le texte visible sur cette image de carte d'identité sénégalaise. Retourne uniquement le texte brut, sans commentaire.",
                    },
                ],
            }],
            max_tokens=1024,
        )
        return response.choices[0].message.content or ""
