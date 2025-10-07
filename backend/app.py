from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, Dict, List

from services.nlp_service import parse_query
from services.predict_service import ensure_model, predict_price, REQUIRED_FEATURES

app = FastAPI(title="Milano Real Estate – NLP + Price API", version="1.0.0")

# Allow SPA from file:// or http://localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"]
    ,allow_headers=["*"]
)

class ParseRequest(BaseModel):
    query: str

class ParseResponse(BaseModel):
    features: Dict[str, Any]
    missing: List[str]
    follow_up: str

class PredictRequest(BaseModel):
    features: Dict[str, Any]

class PredictResponse(BaseModel):
    predicted_price: float
    explanations: Dict[str, str]


@app.get("/")
def root():
    return {"message": "Milano Real Estate API running. See /docs for Swagger UI."}


@app.on_event("startup")
def startup_event():
    # Auto-create a model if none exists (synthetic training). This keeps the app runnable in minutes.
    ensure_model()


@app.post("/api/parse", response_model=ParseResponse)
def api_parse(req: ParseRequest):
    features, missing, follow = parse_query(req.query)
    return {"features": features, "missing": missing, "follow_up": follow}


@app.post("/api/predict", response_model=PredictResponse)
def api_predict(req: PredictRequest):
    # Enforce NO DEFAULTS: every required feature must be present before prediction.
    present = set(req.features.keys())
    missing = [f for f in REQUIRED_FEATURES if f not in present]
    if missing:
        raise HTTPException(status_code=400, detail={
            "error": "Missing required features for prediction.",
            "missing": missing
        })

    result = predict_price(req.features)
    return result