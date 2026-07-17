# Outils & Technologies — CNI Sénégal OCR

## Langage

### Python 3.11
Langage principal du projet. Utilisé pour toute la logique métier, l'API, l'OCR et la base de données.

---

## API Web

### FastAPI
Framework web Python moderne et rapide basé sur les standards OpenAPI.
- Génère automatiquement une documentation interactive sur `http://localhost:8000/docs`
- Gère la validation des requêtes et réponses automatiquement
- Support natif de l'async/await

### Uvicorn
Serveur ASGI (Asynchronous Server Gateway Interface) qui fait tourner FastAPI.
- Commande de lancement : `uvicorn app.api:app --reload`
- `--reload` redémarre automatiquement à chaque modification de code

### python-multipart
Permet à FastAPI de recevoir des fichiers uploadés (les images recto/verso de la CNI).

---

## OCR (Reconnaissance de texte)

### EasyOCR
Moteur OCR basé sur le deep learning, développé par JaidedAI.
- **Installation** : `pip install easyocr` (aucune dépendance système)
- **Langues supportées** : français, anglais, et +80 autres
- **Fonctionnement** : lit l'image en bloc et retourne le texte détecté
- **Limite** : sensible à la qualité de l'image, résultats dégradés sur photos floues
- **Endpoint** : `POST /extract` et `POST /debug-ocr`

### PaddleOCR
Moteur OCR open source développé par Baidu, basé sur le deep learning.
- **Installation** : `pip install paddlepaddle paddleocr`
- **Langues supportées** : français, anglais, chinois, et +80 autres
- **Fonctionnement** :
  1. Détecte les zones de texte dans l'image (bounding boxes)
  2. Corrige l'angle de chaque zone individuellement
  3. Lit le texte dans chaque zone
- **Avantage sur EasyOCR** : meilleure précision sur les documents structurés (cartes, formulaires), plus rapide
- **Endpoint** : `POST /extract-paddle` et `POST /debug-ocr-paddle`

### Comparaison EasyOCR vs PaddleOCR

| Critère | EasyOCR | PaddleOCR |
|---|---|---|
| Précision sur documents | Moyenne | Bonne |
| Image dégradée | Sensible | Plus robuste |
| Vitesse | Lente | Rapide |
| Taille modèle | ~200MB | ~50MB |
| Installation | pip only | pip only |

---

## Traitement d'image

### OpenCV (`opencv-python-headless`)
Bibliothèque de vision par ordinateur utilisée pour préparer les images avant l'OCR.

Pipeline appliqué sur chaque image (`preprocessing.py`) :
1. **Redimensionnement** — agrandit l'image si largeur < 1000px (OCR plus précis à haute résolution)
2. **Débruitage** — `fastNlMeansDenoising` supprime le bruit de l'image
3. **CLAHE** — améliore le contraste localement (utile sur les zones sombres)
4. **Netteté** — filtre de convolution pour accentuer les contours des lettres
5. **Binarisation Otsu** — convertit en noir/blanc avec seuil automatique
6. **Correction d'inclinaison** — détecte et corrige l'angle de la carte

### NumPy
Bibliothèque de calcul numérique. Utilisée pour manipuler les images sous forme de tableaux de pixels.

---

## Base de données

### PostgreSQL
Système de gestion de base de données relationnelle. Stocke les données extraites des CNI.

Tables :
- `cni_recto` — données de la face avant (nom, prénom, dates, etc.)
- `cni_verso` — données de la face arrière (région, NIN, lignes MRZ, etc.)

### SQLAlchemy 2.x
ORM (Object Relational Mapper) Python. Fait le lien entre les objets Python et les tables PostgreSQL.
- Définit les modèles ORM (`CNIRectoORM`, `CNIVersoORM`)
- Gère les sessions et transactions
- Permet de changer de base de données sans modifier le code métier

### psycopg2
Driver Python pour PostgreSQL. Utilisé par SQLAlchemy pour communiquer avec la base.

---

## Configuration

### python-dotenv
Charge les variables d'environnement depuis le fichier `.env`.

```bash
# .env
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/cni_db
```

---

## Tests

### pytest
Framework de tests Python.
- Commande : `pytest tests/ -v`
- Les tests utilisent des mocks (pas d'EasyOCR ni de base de données réels)

### unittest.mock
Module Python standard pour créer des objets simulés (mocks) dans les tests.
- Simule l'OCR engine sans charger les modèles
- Simule le repository sans connexion base de données

---

## Standards

### ICAO 9303 TD1
Standard international pour les documents de voyage à lecture optique (MRZ).
- Format : 3 lignes × 30 caractères
- Contient : type document, pays, numéro, dates, nom, prénom, NIN
- Validation par chiffres de contrôle (algorithme poids 7-3-1)
- Utilisé dans `mrz_parser.py`

---

## Endpoints disponibles

| Endpoint | Moteur | Description |
|---|---|---|
| `POST /extract` | EasyOCR | Extraction complète + sauvegarde DB |
| `POST /extract-paddle` | PaddleOCR | Extraction complète + sauvegarde DB |
| `POST /debug-ocr` | EasyOCR | Texte brut OCR sans traitement |
| `POST /debug-ocr-paddle` | PaddleOCR | Texte brut OCR sans traitement |
| `GET /docs` | — | Documentation interactive Swagger |
