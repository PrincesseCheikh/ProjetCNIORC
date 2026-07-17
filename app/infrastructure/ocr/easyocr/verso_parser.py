"""
Verso parser optimisé pour EasyOCR.
Texte sur une seule ligne, MRZ collée, accents OCR (Ú→U).
"""
import re
from typing import Optional

PATTERNS: dict[str, str] = {
    # code_pays : INFORMATIONS ELEGTORALES SEN — SEN apres ELEGTORALES
    "code_pays":       r"(?:ELEGTORALES|ELECTORALES|Code\s+Pays|Country)[:\s\"']*([A-Z]{3})(?=\s)",
    "numero_electeur": r"(?:Num[eé]ro?\s+d['\"]?\s*[ÉEUÚeéuú]lecteur|Numero\s+d\s+lecteur)[:\s]*(\d{6,12})",
    # region+departement : Departement DAKAR PIKINE — groupe1=dep, groupe2=region
    "region":          r"(?:D[eé]partement)\s+([A-Z][A-Za-zÀ-ÿ\-]+)\s+([A-Z][A-Za-zÀ-ÿ\-]+)",
    "departement":     r"(?:D[eé]partement)\s+([A-Z][A-Za-zÀ-ÿ\-]+)\s+([A-Z][A-Za-zÀ-ÿ\-]+)",
    "arrondissement":  r"(?:Arrondissement)\s+([A-Z][A-Za-zÀ-ÿ\-]+)(?=\s+(?:Commune|$))",
    "commune":         r"(?:Commune)\s+([A-Z][A-Za-zÀ-ÿ\-]+)(?=\s+(?:Lieu|$))",
    # lieu_vote : Lieu de vole Bureau 1 ECOLE MOUR SECK 10
    "lieu_vote":       r"(?:Lieu\s+de\s+vo[lt][eo])\s+Bureau\s+\d+\s+([A-Z][A-Z\s]+?)(?=\s+\d+\s+NIN)",
    "bureau":          r"(?:Bureau)\s+(\d{1,10})",
    "nin":             r"(?:NIN)\s+(\d[\d\s]{6,25}\d)",
}

# EasyOCR : 3 lignes MRZ separees par un espace simple, sans \s dans les groupes
_MRZ_SPLIT_RE = re.compile(r"(I[<A-Z0-9]{28,44}) ([0-9A-Z<]{28,44}) ([A-Z<]{28,44})")
_MRZ_LINE_RE = re.compile(r"^[A-Za-z0-9<\s]{28,50}$")


def _find(pattern: str, text: str, group: int = 1) -> Optional[str]:
    m = re.search(pattern, text, re.IGNORECASE)
    return m.group(group).strip() if m else None


def _clean_nin(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    cleaned = re.sub(r"\s+", "", raw)
    return cleaned if len(cleaned) >= 8 else None


def _normalize_mrz(line: str) -> str:
    return re.sub(r"\s+", "", line).upper().strip()


def _extract_mrz_lines(text: str) -> list[Optional[str]]:
    lines = [
        _normalize_mrz(l)
        for l in text.splitlines()
        if _MRZ_LINE_RE.match(l.strip()) and len(re.sub(r"\s+", "", l)) >= 28
    ]
    if len(lines) >= 2:
        return [lines[i] if i < len(lines) else None for i in range(3)]

    m = _MRZ_SPLIT_RE.search(text.upper())
    if m:
        return [m.group(i) for i in (1, 2, 3)]

    return [None, None, None]


def parse_verso(text: str) -> dict:
    result = {field: _find(p, text) for field, p in PATTERNS.items()}
    # region=groupe2, departement=groupe1
    result["region"]      = _find(PATTERNS["region"], text, group=2)
    result["departement"] = _find(PATTERNS["departement"], text, group=1)
    result["nin"] = _clean_nin(result["nin"])
    mrz = _extract_mrz_lines(text)
    result["mrz_ligne1"], result["mrz_ligne2"], result["mrz_ligne3"] = mrz
    return result
