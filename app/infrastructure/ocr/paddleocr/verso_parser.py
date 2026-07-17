"""
Verso parser optimisé pour PaddleOCR.
Mots collés (CodePays, Lieudevote), chaque valeur sur sa propre ligne.
"""
import re
from typing import Optional

PATTERNS: dict[str, str] = {
    # code_pays : CodePays\nINFORMATIONSELECTORALES\n"SEN
    "code_pays":       r'(?:CodePays|Code\s*Pays)\n(?:[^\n]*\n){0,2}["\']*([A-Z]{3})(?=\s|\n|$)',
    "numero_electeur": r"(\d{6,12})\s*\n\s*(?:Numero\s*d['\s]?[eé]lecteur)",
    # region : Departement\nPIKINE\nDAKAR — DAKAR est la 2ème valeur après Departement
    "region":          r"Departement\n[A-Z]+\n([A-Z]+)",
    "departement":     r"(?:^|\n)(?:Departement)\s*\n\s*([A-Z][A-Za-zÀ-ÿ\-]+)",
    "arrondissement":  r"(?:^|\n)(?:Arrondissement)\s*\n\s*([A-Z][A-Za-zÀ-ÿ\-]+)",
    # commune : Commane\n4\nMBAO — u absent dans Commane
    "commune":         r"Comm[ua]n[ea]\n[^\n]*\n([A-Z]{3,})",
    # lieu_vote + bureau : Lieudevote\nBureau\nECOLEMOURSECK\n10
    "lieu_vote":       r"(?:Lieudevote|Lieu\s*de\s*vote)\nBureau\n([A-Z][A-Z\s]{2,60})\n\d+",
    "bureau":          r"(?:Lieudevote|Lieu\s*de\s*vote)\nBureau\n[A-Z][A-Z\s]{2,60}\n(\d+)",
    "nin":             r"(?:NIN)\s*(\d[\d\s]{6,25}\d)",
}

_MRZ_LINE_RE = re.compile(r"^[A-Z0-9<]{28,44}$")


def _find(pattern: str, text: str) -> Optional[str]:
    m = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return m.group(1).strip() if m else None


def _clean_nin(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    cleaned = re.sub(r"\s+", "", raw)
    return cleaned if len(cleaned) >= 8 else None


def _extract_mrz_lines(text: str) -> list[Optional[str]]:
    lines = [
        l.strip().upper()
        for l in text.splitlines()
        if _MRZ_LINE_RE.match(l.strip().upper())
    ]
    return [lines[i] if i < len(lines) else None for i in range(3)]


def parse_verso(text: str) -> dict:
    result = {field: _find(p, text) for field, p in PATTERNS.items()}
    result["nin"] = _clean_nin(result["nin"])
    mrz = _extract_mrz_lines(text)
    result["mrz_ligne1"], result["mrz_ligne2"], result["mrz_ligne3"] = mrz
    return result
