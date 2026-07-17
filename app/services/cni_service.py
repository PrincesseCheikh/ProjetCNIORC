from typing import Callable, Protocol
from time import perf_counter
from app.domain.models import CNIRectoData, CNIVersoData, CNIResult
from app.infrastructure.mrz_parser import parse_mrz
from app.infrastructure.preprocessing import preprocess_bytes
from app.repositories.cni_repository import CNIRepository


class OCREngine(Protocol):
    def read(self, image) -> str: ...


class CNIExtractionService:
    """Orchestre le pipeline d'extraction CNI. Dépend d'abstractions, pas d'implémentations."""

    def __init__(
        self,
        ocr_engine: OCREngine,
        repository: CNIRepository,
        parse_recto: Callable[[str], dict],
        parse_verso: Callable[[str], dict],
    ):
        self._ocr = ocr_engine
        self._repository = repository
        self._parse_recto = parse_recto
        self._parse_verso = parse_verso

    def debug(self, recto_bytes: bytes, verso_bytes: bytes) -> dict:
        """Retourne le texte brut OCR sans parsing ni sauvegarde."""
        return {
            "recto_text": self._ocr.read(preprocess_bytes(recto_bytes)),
            "verso_text": self._ocr.read(preprocess_bytes(verso_bytes)),
        }

    def extract(self, recto_bytes: bytes, verso_bytes: bytes) -> CNIResult:
        t0 = perf_counter()
        recto_img = preprocess_bytes(recto_bytes)
        verso_img = preprocess_bytes(verso_bytes)

        recto_raw = self._parse_recto(self._ocr.read(recto_img))
        verso_raw = self._parse_verso(self._ocr.read(verso_img))

        mrz_lines = [verso_raw.get(f"mrz_ligne{i}") for i in (1, 2, 3)]
        mrz = parse_mrz([l for l in mrz_lines if l])

        if mrz and mrz.valid:
            recto_raw.setdefault("numero_cni", mrz.numero_cni)
            recto_raw.setdefault("nom", mrz.nom)
            recto_raw.setdefault("prenom", mrz.prenom)
            recto_raw.setdefault("sexe", mrz.sexe)
            recto_raw.setdefault("date_expiration", mrz.date_expiration)
            verso_raw.setdefault("code_pays", mrz.code_pays)
            verso_raw.setdefault("nin", mrz.nin)

        numero_cni = recto_raw.get("numero_cni")
        if not numero_cni:
            raise ValueError("Numéro CNI non détecté dans l'image")

        recto = CNIRectoData(numero_cni=numero_cni, **{
            k: v for k, v in recto_raw.items() if k != "numero_cni"
        })
        verso = CNIVersoData(numero_cni=numero_cni, **{
            k: v for k, v in verso_raw.items() if k != "numero_cni"
        })

        self._repository.save(recto, verso)

        return CNIResult(
            recto=recto,
            verso=verso,
            mrz_valid=mrz.valid if mrz else False,
            duree_ms=round((perf_counter() - t0) * 1000, 1),
        )
