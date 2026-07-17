from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CNIRectoData:
    numero_cni: str
    prenom: Optional[str] = None
    nom: Optional[str] = None
    sexe: Optional[str] = None
    taille: Optional[float] = None
    lieu_naissance: Optional[str] = None
    date_delivrance: Optional[str] = None
    date_expiration: Optional[str] = None
    centre_enregistrement: Optional[str] = None
    adresse_domicile: Optional[str] = None


@dataclass
class CNIVersoData:
    numero_cni: str
    code_pays: Optional[str] = None
    numero_electeur: Optional[str] = None
    region: Optional[str] = None
    departement: Optional[str] = None
    arrondissement: Optional[str] = None
    commune: Optional[str] = None
    lieu_vote: Optional[str] = None
    bureau: Optional[str] = None
    nin: Optional[str] = None
    mrz_ligne1: Optional[str] = None
    mrz_ligne2: Optional[str] = None
    mrz_ligne3: Optional[str] = None


@dataclass
class CNIResult:
    recto: CNIRectoData
    verso: CNIVersoData
    mrz_valid: bool = False
    duree_ms: float = 0.0
