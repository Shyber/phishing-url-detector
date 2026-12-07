"""Score one URL with the final model (XGBoost on Set B).

The features come from src/features.py, the same code as in training, so there is no
train/serve mismatch. Only the URL text is used: the page is never visited.
"""
from functools import lru_cache
from pathlib import Path

import pandas as pd
from xgboost import XGBClassifier

from src.features import extract_features

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "xgb_set_b.json"
DEFAULT_THRESHOLD = 0.5  # same default as the notebook; see the report for other thresholds

# Three risk levels, fixed on the probability (they do not depend on the request threshold).
# WARN_THRESHOLD is the usual 0.5. BLOCK_THRESHOLD (0.80) is the strict threshold chosen on the
# out-of-fold predictions of the training set for 1% false positives (notebook 04).
WARN_THRESHOLD = 0.5
BLOCK_THRESHOLD = 0.80


def risk_level(probability):
    """high: block, medium: warn the user, low: let it pass."""
    if probability >= BLOCK_THRESHOLD:
        return "high"
    if probability >= WARN_THRESHOLD:
        return "medium"
    return "low"


@lru_cache(maxsize=1)
def load_model(path=MODEL_PATH):
    model = XGBClassifier()
    model.load_model(path)
    return model


def predict_url(url, threshold=DEFAULT_THRESHOLD):
    """Return the phishing probability, the label and the risk level for one URL string."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")
    model = load_model()
    features = pd.DataFrame([extract_features(url, mode="host")])
    features = features[model.get_booster().feature_names]  # same column order as training
    probability = float(model.predict_proba(features)[0, 1])
    return {
        "url": url,
        "phishing_probability": round(probability, 4),
        "threshold": threshold,
        "label": "phishing" if probability >= threshold else "legitimate",
        "risk_level": risk_level(probability),
    }
