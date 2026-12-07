"""REST API for the phishing URL detector.

Run from the repo root:  uvicorn api.main:app --reload
Docs (Swagger):          http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.inference import DEFAULT_THRESHOLD, load_model, predict_url

app = FastAPI(
    title="Phishing URL detector",
    description="Scores a URL from its text only (host features). The page is never visited. "
                "Results describe PhiUSIIL-like data; see the report for the limits.",
    version="0.2.0",
)


class PredictRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=4096, examples=["http://paypal-login.web.app/verify"])
    threshold: float = Field(DEFAULT_THRESHOLD, ge=0.0, le=1.0,
                             description="Probability above which the URL is called phishing.")


class PredictResponse(BaseModel):
    url: str
    phishing_probability: float
    threshold: float
    label: str
    risk_level: str = Field(..., description="low (let it pass), medium (warn the user) or high (block). "
                            "Fixed on the probability: medium from 0.5, high from 0.80.")


@app.get("/health")
def health():
    load_model()  # fails clearly if the model file is missing
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    try:
        return predict_url(request.url, request.threshold)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
