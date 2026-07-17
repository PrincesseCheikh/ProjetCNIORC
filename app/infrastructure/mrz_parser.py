"""MRZ parser — ICAO 9303 TD1 (3 lignes × 30 caractères)"""
from dataclasses import dataclass
from typing import Optional

MRZ_WEIGHTS = [7, 3, 1]


def _check_digit(s: str) -> int:
    total = 0
    for i, c in enumerate(s):
        val = int(c) if c.isdigit() else (ord(c) - 55 if c.isalpha() else 0)
        total += val * MRZ_WEIGHTS[i % 3]
    return total % 10


def _decode_date(raw: str) -> str:
    """YYMMDD → YYYY-MM-DD (pivot : YY < 30 → 20xx, sinon 19xx)."""
    yy, mm, dd = raw[:2], raw[2:4], raw[4:6]
    year = int(yy) + (2000 if int(yy) < 30 else 1900)
    return f"{year}-{mm}-{dd}"


def _clean(s: str) -> str:
    return s.replace("<", " ").strip()


@dataclass
class MRZData:
    document_type: str
    code_pays: str
    numero_cni: str
    nom: str
    prenom: str
    date_naissance: str
    sexe: Optional[str]
    date_expiration: str
    nin: str
    valid: bool
    raw: list[str]


def parse_mrz(lines: list[str]) -> Optional[MRZData]:
    """Parse 3 lignes MRZ TD1. Retourne None si les lignes sont insuffisantes."""
    if len(lines) < 3:
        return None

    line_document, line_personal, line_name = [
        l.upper().replace(" ", "") for l in lines[:3]
    ]

    if not all(len(l) >= 28 for l in (line_document, line_personal, line_name)):
        return None

    doc_type  = line_document[0:2].rstrip("<")
    code_pays = line_document[2:5].rstrip("<")
    numero    = line_document[5:14].rstrip("<")

    dob_raw   = line_personal[0:6]
    dob_check = int(line_personal[6]) if line_personal[6].isdigit() else -1
    sexe      = line_personal[7]
    exp_raw   = line_personal[8:14]
    exp_check = int(line_personal[14]) if line_personal[14].isdigit() else -1
    nin       = line_personal[15:28].rstrip("<")

    parts  = line_name[:30].split("<<", 1)
    nom    = _clean(parts[0])
    prenom = _clean(parts[1]) if len(parts) > 1 else ""

    valid = (
        _check_digit(dob_raw) == dob_check and
        _check_digit(exp_raw) == exp_check
    )

    return MRZData(
        document_type=doc_type,
        code_pays=code_pays,
        numero_cni=numero,
        nom=nom,
        prenom=prenom,
        date_naissance=_decode_date(dob_raw),
        sexe=sexe if sexe in ("M", "F") else None,
        date_expiration=_decode_date(exp_raw),
        nin=nin,
        valid=valid,
        raw=[line_document, line_personal, line_name],
    )
