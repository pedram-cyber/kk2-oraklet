# KK2 – Oraklet

Oraklet ar ett REST-API byggt med FastAPI. Applikationen tar emot en CSV-fil, analyserar datan med Pandas och later anvandaren stalla fragor om datasetet. Svaret skapas via en egen typad Runnable-kedja med SmolLM2.

## Installation

```bash
uv sync
```

## Starta applikationen

```bash
uv run uvicorn app.main:app --reload
```

Swagger finns pa:

```text
http://127.0.0.1:8000/docs
```

## Endpoints

### GET /health

Kontrollerar att API:t ar igang.

```bash
curl http://127.0.0.1:8000/health
```

### POST /data/upload

Laddar upp en CSV-fil och returnerar metadata.

```bash
curl -X POST "http://127.0.0.1:8000/data/upload" \
  -F "file=@players_small.csv"
```

### GET /data/stats

Returnerar beskrivande statistik fran Pandas `describe()`.

```bash
curl http://127.0.0.1:8000/data/stats
```

### POST /ai/ask

Staller en fraga om det uppladdade datasetet.

```bash
curl -X POST "http://127.0.0.1:8000/ai/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"Vilken kolumn har hogst medelvarde?"}'
```

## Runnable-kedjan

AI-flodet gar genom tre steg:

```text
PromptBuilder | LLMRunner | ResponseParser
```

Varje steg anvander Pydantic-modeller for indata och utdata. Det gor kedjan enklare att testa och byta ut steg i.

## Tester

```bash
uv run pytest app/tests/ -v
```

Testerna tacker bland annat:

- Health-endpoint
- CSV-uppladdning
- Felaktig filtyp
- Tom CSV
- Statistik utan uppladdat dataset
- Fraga utan uppladdat dataset
- Kedjesteg i isolation
- Mockad modell for `/ai/ask`

## Miljovariabler

Skapa en `.env`-fil om HuggingFace API ska anvandas. For lokal korning med `transformers.pipeline` behovs normalt ingen API-nyckel.

`.env` ska inte checkas in i Git.
