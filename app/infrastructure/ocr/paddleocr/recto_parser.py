"""
Recto parser optimisé pour PaddleOCR.
Chaque valeur sur sa propre ligne après le label, mots parfois collés.
Structure typique : Taille\n16/02/2002\nM\n175.cm
"""
import re
from typing import Optional

PATTERNS: dict[str, str] = {
    "numero_cni":      r"(?:N\s*de\s+la\s+carte\s+didentite)[:\s]*\n?\s*([\dA-Z][\dA-Z\s\-]{8,24})(?=\s*\n)",
    "prenom":          r"(?:Prenoms?)\s*\n\s*([A-ZÀ-Ÿa-zà-ÿ\-]+)",
    "nom":             r"(?:^|\n)Nom\s*\n\s*([A-ZÀ-Ÿa-zà-ÿ\-]+)",
    # sexe : Taille\n16/02/2002\nM\n175.cm — M est entre la date et la taille
    "sexe":            r"Taille\n\d{2}/\d{2}/\d{4}\n([MF])\n",
    "lieu_naissance":  r"Lieu\s+den[ao][is]{1,3}[eo]n[cs]?\s*\n([^\n]{2,40})",
    "date_delivrance": r"(?:Dated[eo]deliv[ir][ia]n[cs][ae]|Date\s*de\s*d[eé]livrance)\n(?:[^\n]*\n){0,2}(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})",
    "date_expiration": r"(?:Datadexpiration|Data\s*d['\s]?expiration)\n(?:[^\n]*\n){0,3}(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})",
    "centre_enregistrement": r"(?:Cantred['\s]?enregistrement|Centre\s*d['\s]?enregistrement)\s*\n?\s*([^\n]+)",
    "adresse_domicile": r"(?:Adresse\s+du\s+domicile|Adresse|Domicile)\s*\n?\s*([^\n]+)",
}


def _find(pattern: str, text: str) -> Optional[str]:
    m = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return m.group(1).strip() if m else None


def _find_taille(text: str) -> Optional[str]:
    """Taille\n16/02/2002\nM\n175.cm — capturer avant le point/cm"""
    m = re.search(r"Taille\n(\d{2}/\d{2}/\d{4})\n[MF]\n(\d{2,3})[.,]?", text, re.IGNORECASE | re.MULTILINE)
    return m.group(2) if m else None


def _clean_numero_cni(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    cleaned = re.sub(r"[\s\-]+", "", raw)
    return cleaned if len(cleaned) >= 8 else None


def _parse_date(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    m = re.match(r"(\d{2})[/\-\.](\d{2})[/\-\.](\d{4})", raw)
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def _parse_taille(raw: Optional[str]) -> Optional[float]:
    if not raw:
        return None
    try:
        value = float(raw.replace(",", ".").replace(" ", ""))
        if value > 10:
            value = value / 100
        return value if 0.5 <= value <= 2.5 else None
    except ValueError:
        return None


def parse_recto(text: str) -> dict:
    raw = {field: _find(p, text) for field, p in PATTERNS.items()}
    raw["numero_cni"]      = _clean_numero_cni(raw["numero_cni"])
    raw["date_delivrance"] = _parse_date(raw["date_delivrance"])
    raw["date_expiration"] = _parse_date(raw["date_expiration"])
    raw["taille"]          = _parse_taille(_find_taille(text))
    return raw
