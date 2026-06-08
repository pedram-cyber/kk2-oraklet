from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
import io
import logging
from app.schemas import DatasetInfo, AskRequest, AskResponse
from app.data import store_dataset, get_dataset, get_stats
from app.chain.pipeline import oraklet
from app.chain.steps import PromptBuilderInput
from app.config import MODEL_NAME

# Konfigurerar loggning for applikationen
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

app = FastAPI()

# Healthcheck-endpoint
@app.get("/health")
def health():
    logger.info("Health check anropad")
    return {"status": "ok"}

# Tar emot en CSV-fil och sparar den i minnet
@app.post("/data/upload", response_model=DatasetInfo)
async def upload(file: UploadFile = File(...)):
    logger.info(f"Filuppladdning startad: {file.filename}")
    if not file.filename.endswith(".csv"):
        logger.warning(f"Ogiltig filtyp: {file.filename}")
        raise HTTPException(status_code=400, detail="Endast CSV-filer accepteras")
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        logger.warning(f"Filen ar for stor: {len(contents)} bytes")
        raise HTTPException(status_code=400, detail="Filen ar for stor, max 5MB")
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="Filen ar tom")
    try:
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as e:
        logger.error(f"Kunde inte lasa CSV: {e}")
        raise HTTPException(status_code=400, detail="Filen kunde inte lasas")
    if df.empty:
        raise HTTPException(status_code=400, detail="Filen ar tom")
    store_dataset(df)
    logger.info(f"Dataset uppladdat: {len(df)} rader, {list(df.columns)} kolumner")
    return DatasetInfo(
        rows=len(df),
        columns=list(df.columns),
        dtypes={col: str(dtype) for col, dtype in df.dtypes.items()}
    )

# Returnerar beskrivande statistik fran det uppladdade datasetet
@app.get("/data/stats")
def stats():
    if get_dataset() is None:
        logger.warning("Stats anropad utan uppladdat dataset")
        raise HTTPException(status_code=404, detail="Inget dataset uppladdat")
    logger.info("Stats returneras")
    return get_stats()

# Tar emot en fraga och returnerar svar fran AI-kedjan
@app.post("/ai/ask", response_model=AskResponse)
def ask(body: AskRequest):
    logger.info(f"Fraga mottagen: {body.question}")
    if get_dataset() is None:
        logger.warning("Ask anropad utan uppladdat dataset")
        raise HTTPException(status_code=400, detail="Ladda upp ett dataset forst")
    try:
        result = oraklet.invoke(
            PromptBuilderInput(question=body.question, stats=get_stats())
        )
    except Exception as e:
        logger.error(f"Fel i AI-kedjan: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    logger.info("Svar genererat fran AI-kedjan")
    return AskResponse(
        question=body.question,
        answer=result.answer,
        model=MODEL_NAME
    )