import base64
import json
import os
import re
import cv2
import numpy as np

PROMPT = """Tu es un expert en lecture de cartes d'identité sénégalaises (CNI CEDEAO).
Analyse les deux images (recto et verso) et extrais exactement ces champs en JSON.
Si un champ est illisible ou absent, mets null.

Champs attendus :
{
  "recto": {
    "numero_cni": "...",
    "prenom": "...",
    "nom": "...",
    "sexe": "M ou F",
    "taille": nombre décimal en mètres (ex: 1.75),
    "lieu_naissance": "...",
    "date_delivrance": "YYYY-MM-DD",
    "date_expiration": "YYYY-MM-DD",
    "centre_enregistrement": "...",
    "adresse_domicile": "..."
  },
  "verso": {
    "code_pays": "SEN",
    "numero_electeur": "...",
    "region": "...",
    "departement": "...",
    "arrondissement": "...",
    "commune": "...",
    "lieu_vote": "...",
    "bureau": "...",
    "nin": "...",
    "mrz_ligne1": "...",
    "mrz_ligne2": "...",
    "mrz_ligne3": "..."
  }
}

Retourne UNIQUEMENT le JSON, sans markdown, sans explication."""


def _to_b64(image: np.ndarray) -> str:
    if image.ndim == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    _, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return base64.b64encode(buf.tobytes()).decode()


def extract_with_grok(recto_img: np.ndarray, verso_img: np.ndarray) -> dict:
    from openai import OpenAI
    client = OpenAI(
        api_key=os.environ["GROQ_API_KEY"],
        base_url="https://api.groq.com/openai/v1",
    )

    response = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{_to_b64(recto_img)}"}},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{_to_b64(verso_img)}"}},
                {"type": "text", "text": PROMPT},
            ],
        }],
        max_tokens=2048,
        temperature=0,
    )

    content = response.choices[0].message.content or "{}"
    # Nettoyer si Grok entoure avec ```json ... ```
    content = re.sub(r"^```[a-z]*\s*|\s*```$", "", content.strip())
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"error": "Réponse Grok non parseable", "raw": content}
