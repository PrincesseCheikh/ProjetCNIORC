# CNI Sénégal — OCR & Extraction

Chaîne de traitement pour l'extraction automatique des données de la Carte Nationale d'Identité sénégalaise.

## Structure (Clean Architecture)

```
ProjetORCCNI/
├── app/
│   ├── domain/
│   │   └── models.py              # Entités pures du domaine (CNIRectoData, CNIVersoData, CNIResult)
│   ├── infrastructure/
│   │   ├── db/
│   │   │   ├── config.py          # Création du moteur SQLAlchemy (build_engine)
│   │   │   ├── models.py          # Modèles ORM (CNIRectoORM, CNIVersoORM)
│   │   │   └── session.py         # Gestion de session (get_db, init_session)
│   │   ├── ocr/
│   │   │   ├── engine.py          # Protocole OCREngine + EasyOCREngine
│   │   │   ├── recto_parser.py    # Parsing champs recto (regex externalisées)
│   │   │   └── verso_parser.py    # Parsing champs verso + détection MRZ
│   │   ├── mrz_parser.py          # Parser MRZ ICAO TD1
│   │   └── preprocessing.py       # Pipeline image OpenCV (pipeline unifié)
│   ├── repositories/
│   │   └── cni_repository.py      # Protocole CNIRepository + implémentation SQLAlchemy
│   ├── services/
│   │   └── cni_service.py         # Orchestration métier (CNIExtractionService)
│   └── api.py                     # Handler FastAPI (délègue au service)
├── sql/
│   └── init.sql                   # DDL PostgreSQL
├── tests/
│   └── test_extraction.py         # Tests unitaires avec mocks
└── requirements.txt
```

## Principes appliqués

| Principe | Application |
|----------|-------------|
| SRP | Chaque module a une seule raison de changer |
| OCP | Patterns regex externalisés dans des dicts — extension sans modification |
| DIP | `OCREngine` et `CNIRepository` sont des protocoles — les couches hautes ne dépendent pas des détails |
| DRY | Pipeline image unifié dans `_apply_pipeline()` |
| Clean Architecture | domain → services → repositories → infrastructure → api |

## Installation

```bash
pip install -r requirements.txt
```

## Configuration PostgreSQL

```bash
psql -U postgres -c "CREATE DATABASE cni_db;"
psql -U postgres -d cni_db -f sql/init.sql
```

## Variables d'environnement

```bash
# Obligatoire — pas de valeur par défaut
set DATABASE_URL=postgresql://postgres:<password>@localhost:5432/cni_db
```

## Lancer l'API

```bash
uvicorn app.api:app --reload
```

Documentation interactive : `http://localhost:8000/docs`

## Tests

```bash
pytest tests/ -v
```

## Flux de traitement

```
bytes → preprocess_bytes()
           ↓
       OCREngine.read()  ←── protocole (EasyOCR / Tesseract / PaddleOCR)
           ↓
   parse_recto() / parse_verso()
           ↓
       parse_mrz()  (enrichissement si MRZ valide)
           ↓
   CNIExtractionService  ←── logique métier isolée
           ↓
   CNIRepository.save()  ←── protocole (SQLAlchemy / mock en test)
           ↓
       PostgreSQL
```
