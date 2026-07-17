"""
Recto parser optimisé pour EasyOCR.
Texte sur une seule longue ligne, déformations spécifiques EasyOCR.
"""
import re
from typing import Optional

PATTERNS: dict[str, str] = {
    "numero_cni":      r"(?:N[:\s°o]*(?:de\s+la\s+carte\s+)?d['']?[Ii]dentit[eé])[:\s]*([\dA-Z][\dA-Z\s\-]{8,24})(?=\s*Pr[eé]nom)",
    "prenom":          r"(?:Pr[eé]nom[s]?)[:\s]+([A-ZÀ-Ÿa-zà-ÿ\-]+)",
    "nom":             r"\bNom[:\s]+([A-ZÀ-Ÿa-zà-ÿ\-]+)",
    "sexe":            r"(?:S[eo][xr][eo][a]?).{0,80}?([MF])(?=\s)",
    # taille : sauter date + sexe avant de capturer la valeur numérique
    "taille":          r"(?:Ta[il]{2,4}[eél])[:\s]+\d{2}/\d{2}/\d{4}\s+[MF]\s+(\d{2,3})",
    # lieu_naissance : naissonco = n-a-i-s-s-o-n-c-o, [is]{1,3} pour couvrir iss
    "lieu_naissance":  r"(?:J[eo]u\s+d[eo]\s+n[ao][is]{1,3}[eo]n[cs][eo]|Lieu\s+de\s+naissance|N[eé][e]?\s+[àa])\s+([A-Z][A-Z\s]{2,40}?)(?=\s+Dole|\s+D[o0][l1][eé])",
    # date_delivrance : Dole d0 dolmance DataFoxpkration 13/08/2021
    "date_delivrance": r"dolmance\s+\S+\s+(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})",
    # date_expiration : DataFoxpkration 13/08/2021 12/08/2031 — prendre la 2ème date
    "date_expiration": r"(?:DataFoxpkration|Data[Ff][eo]xp[ik]r[aâ]t[il][eo]n|Expire\s+le|Date\s+d.expiration)\s+\d{2}/\d{2}/\d{4}\s+(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})",
    "centre_enregistrement": r"(?:C[eo]nt[eo]\s+d[eo]n[rn][eo]g[il]st[eo]m[eo]nt|Centre\s+d.enregistrement)[:\s]+([^\n]+)",
    "adresse_domicile": r"(?:Adresse\s+du\s+domicile|Adresse|Domicile)[:\s]+([^\n]+)",
}


def _find(pattern: str, text: str) -> Optional[str]:
    m = re.search(pattern, text, re.IGNORECASE)
    return m.group(1).strip() if m else None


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
    raw["taille"]          = _parse_taille(raw["taille"])
    return raw
