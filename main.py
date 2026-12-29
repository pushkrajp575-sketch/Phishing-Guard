import math
import os
import re
from pathlib import Path
from urllib.parse import urlparse

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Phishing URL Detector API", version="1.0.0")

# CORS for Streamlit Cloud
frontend_origin = os.getenv("FRONTEND_ORIGIN", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin.rstrip("/")] if frontend_origin != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = Path(__file__).with_name("phishing-model.joblib")
bundle = joblib.load(MODEL_PATH)
model = bundle["model"]
FEATURES = bundle["features"]

SUSPICIOUS_WORDS = [
    "login", "verify", "update", "secure", "account", "bank",
    "paypal", "signin", "confirm", "password", "free", "bonus",
    "webscr", "ebay", "admin", "support",
]


def extract_features(url: str) -> dict:
    parsed = urlparse(url if "://" in url else f"http://{url}")
    hostname = parsed.netloc or ""
    clean_url = hostname + parsed.path  # matches bare-domain length in training CSV
    has_ip = 1 if re.search(r"(\d{1,3}\.){3}\d{1,3}", hostname) else 0
    lower_url = url.lower()

    return {
        "url_length": len(clean_url),
        "num_dots": hostname.count("."),
        "has_https": 1 if parsed.scheme.lower() == "https" else 0,
        "has_ip": has_ip,
        "num_subdirs": parsed.path.count("/"),
        "num_params": url.count("?") + url.count("&"),
        "suspicious_words": sum(1 for w in SUSPICIOUS_WORDS if w in lower_url),
        "special_char_count": sum(url.count(c) for c in "-_%@=~"),
        "digits_count": sum(c.isdigit() for c in url),
    }



class URLRequest(BaseModel):
    url: str = Field(..., min_length=4, example="http://login-verify-bank.xyz/update?id=123")


@app.get("/")
def root():
    return {
        "message": "Phishing URL Detector API is live",
        "health": "/health",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(req: URLRequest):
    try:
        feats = extract_features(req.url.strip())
        df = pd.DataFrame([feats])[FEATURES]
        proba = float(model.predict_proba(df)[0][1])
        label = "Phishing" if proba >= 0.65 else "Legitimate"

        return {
            "url": req.url.strip(),
            "prediction": label,
            "phishing_probability": round(proba * 100, 2),
            "features": feats,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
