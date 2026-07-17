from contextlib import asynccontextmanager
from dataclasses import asdict
from time import perf_counter
import cv2

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from sqlalchemy.orm import Session

from app.infrastructure.db.config import build_engine
from app.infrastructure.db.session import init_session, get_db
from app.infrastructure.ocr.easyocr.engine import EasyOCREngine
from app.infrastructure.ocr.easyocr.recto_parser import parse_recto as easy_parse_recto
from app.infrastructure.ocr.easyocr.verso_parser import parse_verso as easy_parse_verso
from app.infrastructure.ocr.paddleocr.engine import PaddleOCREngine
from app.infrastructure.ocr.paddleocr.recto_parser import parse_recto as paddle_parse_recto
from app.infrastructure.ocr.paddleocr.verso_parser import parse_verso as paddle_parse_verso
from app.repositories.cni_repository import SQLAlchemyCNIRepository
from app.services.cni_service import CNIExtractionService
from app.infrastructure.mrz_parser import parse_mrz
from app.infrastructure.ocr.grok.extractor import extract_with_grok
from app.infrastructure.preprocessing import preprocess_bytes


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = build_engine()
    init_session(engine)
    yield


app = FastAPI(title="CNI Sénégal — OCR API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_easy_engine = EasyOCREngine()
_paddle_engine = PaddleOCREngine()


def get_service(db: Session = Depends(get_db)) -> CNIExtractionService:
    return CNIExtractionService(
        ocr_engine=_easy_engine,
        repository=SQLAlchemyCNIRepository(db),
        parse_recto=easy_parse_recto,
        parse_verso=easy_parse_verso,
    )


def get_paddle_service(db: Session = Depends(get_db)) -> CNIExtractionService:
    return CNIExtractionService(
        ocr_engine=_paddle_engine,
        repository=SQLAlchemyCNIRepository(db),
        parse_recto=paddle_parse_recto,
        parse_verso=paddle_parse_verso,
    )


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def dashboard():
    return Path("app/templates/dashboard.html").read_text(encoding="utf-8")


@app.post("/preview", summary="Voir l'image après prétraitement",
          response_class=Response)
async def preview_preprocessing(image: UploadFile = File(...)):
    """Retourne l'image prétraitée en PNG — pour vérifier visuellement le pipeline."""
    from app.infrastructure.preprocessing import preprocess_bytes
    processed = preprocess_bytes(await image.read())
    _, buf = cv2.imencode(".png", processed)
    return Response(content=buf.tobytes(), media_type="image/png")


@app.post("/debug-ocr", summary="Texte brut EasyOCR (diagnostic)")
async def debug_ocr(
    recto: UploadFile = File(...),
    verso: UploadFile = File(...),
    service: CNIExtractionService = Depends(get_service),
):
    return JSONResponse(service.debug(await recto.read(), await verso.read()))


@app.post("/debug-ocr-paddle", summary="Texte brut PaddleOCR (diagnostic)")
async def debug_ocr_paddle(
    recto: UploadFile = File(...),
    verso: UploadFile = File(...),
    service: CNIExtractionService = Depends(get_paddle_service),
):
    return JSONResponse(service.debug(await recto.read(), await verso.read()))


@app.post("/extract", summary="Extraire les données d'une CNI via EasyOCR")
async def extract_cni(
    recto: UploadFile = File(...),
    verso: UploadFile = File(...),
    service: CNIExtractionService = Depends(get_service),
):
    try:
        return JSONResponse(asdict(service.extract(await recto.read(), await verso.read())))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.post("/extract-paddle", summary="Extraire les données d'une CNI via PaddleOCR")
async def extract_cni_paddle(
    recto: UploadFile = File(...),
    verso: UploadFile = File(...),
    service: CNIExtractionService = Depends(get_paddle_service),
):
    try:
        return JSONResponse(asdict(service.extract(await recto.read(), await verso.read())))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.post("/extract-grok", summary="Extraire les données d'une CNI via Grok Vision (xAI)")
async def extract_cni_grok(
    recto: UploadFile = File(...),
    verso: UploadFile = File(...),
):
    try:
        t0 = perf_counter()
        recto_img = preprocess_bytes(await recto.read())
        verso_img = preprocess_bytes(await verso.read())
        result = extract_with_grok(recto_img, verso_img)
        result["duree_ms"] = round((perf_counter() - t0) * 1000, 1)
        verso = result.get("verso", {})
        mrz = parse_mrz([verso.get("mrz_ligne1", ""), verso.get("mrz_ligne2", ""), verso.get("mrz_ligne3", "")])
        result["mrz_valid"] = mrz.valid if mrz else False
        return JSONResponse(result)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
