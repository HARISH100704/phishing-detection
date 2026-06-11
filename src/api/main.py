from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv
from loguru import logger

from src.features.url_features import extract_url_features
from src.features.email_features import extract_email_features
from src.models.predictor import PhishingPredictor

load_dotenv()

app = FastAPI(
    title="AI Phishing Detection API",
    description="Detects phishing URLs and emails using ML",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

predictor = None

@app.on_event("startup")
async def startup():
    global predictor
    model_path = os.getenv("MODEL_PATH", "models/xgboost.pkl")
    if os.path.exists(model_path):
        try:
            predictor = PhishingPredictor(model_path)
            logger.info("✅ Model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
    else:
        logger.warning(f"Model not found at {model_path}. Train a model first.")

class URLRequest(BaseModel):
    url: str
    explain: Optional[bool] = False

class EmailRequest(BaseModel):
    raw_email: str
    explain: Optional[bool] = False

@app.get("/")
def root():
    return {"message": "AI Phishing Detection API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": predictor is not None}

@app.post("/analyze/url")
def analyze_url(req: URLRequest):
    if not predictor:
        raise HTTPException(503, "Model not loaded. Run training first.")
    try:
        features = extract_url_features(req.url)
        result = predictor.predict(features)
        result["url"] = req.url
        result["features"] = features
        if req.explain:
            result["explanation"] = predictor.explain(features)
        return result
    except Exception as e:
        logger.error(f"Error analyzing URL: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/email")
def analyze_email(req: EmailRequest):
    if not predictor:
        raise HTTPException(503, "Model not loaded. Run training first.")
    try:
        features = extract_email_features(req.raw_email)
        result = predictor.predict(features)
        result["features"] = features
        if req.explain:
            result["explanation"] = predictor.explain(features)
        return result
    except Exception as e:
        logger.error(f"Error analyzing email: {e}")
        raise HTTPException(status_code=500, detail=str(e))