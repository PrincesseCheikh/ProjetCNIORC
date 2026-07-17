import pytest
from unittest.mock import MagicMock
from app.domain.models import CNIRectoData, CNIVersoData, CNIResult
from app.infrastructure.mrz_parser import parse_mrz, _check_digit
from app.infrastructure.ocr.recto_parser import parse_recto, _parse_date, _parse_taille
from app.infrastructure.ocr.verso_parser import parse_verso
from app.services.cni_service import CNIExtractionService


# ── MRZ ───────────────────────────────────────────────────────────────────────

VALID_MRZ = [
    "ISEN1234567<<<<SEN<<<<<<<<<<<0",
    "9001014M2512315SEN<<<<<<<<4",
    "DIALLO<<MAMADOU<<IBRAHIMA<<<<",
]


def test_check_digit_icao_example():
    assert _check_digit("520727") == 3


def test_parse_mrz_returns_none_on_insufficient_lines():
    assert parse_mrz([]) is None
    assert parse_mrz(["ABC"]) is None


def test_parse_mrz_extracts_country_and_sex():
    result = parse_mrz(VALID_MRZ)
    assert result is not None
    assert result.code_pays == "SEN"
    assert result.sexe == "M"


def test_parse_mrz_extracts_names():
    result = parse_mrz(VALID_MRZ)
    assert result.nom == "DIALLO"
    assert "MAMADOU" in result.prenom


# ── Recto parser ──────────────────────────────────────────────────────────────

RECTO_TEXT = """
République du Sénégal
N° 1234567890123
Nom : DIALLO
Prénom : Mamadou
Sexe : M
Taille : 1,75
Né à : Dakar
Date de délivrance : 15/03/2020
Expire le : 14/03/2030
Centre : Dakar Plateau
Adresse : 12 Rue Félix Faure, Dakar
"""


def test_parse_recto_detects_numero():
    assert parse_recto(RECTO_TEXT)["numero_cni"] is not None


def test_parse_recto_sexe():
    assert parse_recto(RECTO_TEXT)["sexe"] == "M"


def test_parse_recto_dates_normalized():
    data = parse_recto(RECTO_TEXT)
    assert data["date_delivrance"] == "2020-03-15"
    assert data["date_expiration"] == "2030-03-14"


def test_parse_recto_taille_converted_to_float():
    assert parse_recto(RECTO_TEXT)["taille"] == 1.75


# ── Verso parser ──────────────────────────────────────────────────────────────

VERSO_TEXT = """
Pays : SEN
NIN : SN19900101001
N° Électeur : 123456789
Région : Dakar
Département : Dakar
Arrondissement : Plateau
Commune : Dakar Plateau
Lieu de vote : École Primaire Félix Faure
Bureau : 001
ISEN1234567<<<<SEN<<<<<<<<<<<0
9001014M2512315SEN<<<<<<<<4
DIALLO<<MAMADOU<<IBRAHIMA<<<<
"""


def test_parse_verso_nin():
    assert parse_verso(VERSO_TEXT)["nin"] is not None


def test_parse_verso_mrz_lines_detected():
    data = parse_verso(VERSO_TEXT)
    assert data["mrz_ligne1"] is not None
    assert data["mrz_ligne2"] is not None


def test_parse_verso_region():
    assert parse_verso(VERSO_TEXT)["region"] is not None


# ── _parse_date ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,expected", [
    ("15/03/2020", "2020-03-15"),
    ("01-01-1990", "1990-01-01"),
    ("31.12.2025", "2025-12-31"),
    (None, None),
    ("invalid", None),
])
def test_parse_date(raw, expected):
    assert _parse_date(raw) == expected


# ── _parse_taille ─────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,expected", [
    ("1,75", 1.75),
    ("1.80", 1.80),
    (None, None),
    ("abc", None),
])
def test_parse_taille(raw, expected):
    assert _parse_taille(raw) == expected


# ── CNIExtractionService (mock) ───────────────────────────────────────────────

def test_service_raises_on_missing_numero_cni():
    """Le service lève ValueError si le numéro CNI est introuvable."""
    mock_ocr = MagicMock()
    mock_ocr.read.return_value = "texte sans numéro CNI valide"
    mock_repo = MagicMock()

    import numpy as np
    import cv2
    blank = np.zeros((100, 200), dtype=np.uint8)
    _, buf = cv2.imencode(".png", blank)

    service = CNIExtractionService(ocr_engine=mock_ocr, repository=mock_repo)
    with pytest.raises(ValueError, match="Numéro CNI non détecté"):
        service.extract(buf.tobytes(), buf.tobytes())


def test_service_calls_repository_on_success():
    """Le service appelle repository.save() quand l'extraction réussit."""
    mock_ocr = MagicMock()
    mock_ocr.read.return_value = RECTO_TEXT
    mock_repo = MagicMock()

    import numpy as np
    import cv2
    blank = np.zeros((100, 200), dtype=np.uint8)
    _, buf = cv2.imencode(".png", blank)

    service = CNIExtractionService(ocr_engine=mock_ocr, repository=mock_repo)
    result = service.extract(buf.tobytes(), buf.tobytes())

    mock_repo.save.assert_called_once()
    assert isinstance(result, CNIResult)
    assert result.recto.numero_cni is not None
