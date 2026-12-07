"""Basic tests. Run from the repo root after training:  pytest tests"""
import pytest
from fastapi.testclient import TestClient

from api.main import app
from src.inference import BLOCK_THRESHOLD, MODEL_PATH, WARN_THRESHOLD, predict_url, risk_level

pytestmark = pytest.mark.skipif(not MODEL_PATH.exists(), reason="run python -m src.train_final first")
client = TestClient(app)


def test_predict_url_returns_probability_and_label():
    result = predict_url("http://paypal-login.web.app/secure/verify.php?id=8841")
    assert 0.0 <= result["phishing_probability"] <= 1.0
    assert result["label"] in {"phishing", "legitimate"}


def test_threshold_changes_the_label_not_the_probability():
    low = predict_url("https://www.uni-mainz.de", threshold=0.0)
    high = predict_url("https://www.uni-mainz.de", threshold=1.0)
    assert low["phishing_probability"] == high["phishing_probability"]
    assert low["label"] == "phishing" and high["label"] == "legitimate"


def test_ip_host_and_url_without_scheme_do_not_crash():
    assert predict_url("http://185.23.4.1/login")["label"] in {"phishing", "legitimate"}
    assert predict_url("example.com/page")["label"] in {"phishing", "legitimate"}


def test_api_health_and_predict():
    assert client.get("/health").json() == {"status": "ok"}
    response = client.post("/predict", json={"url": "http://paypal-login.web.app/verify"})
    assert response.status_code == 200
    assert set(response.json()) == {"url", "phishing_probability", "threshold", "label", "risk_level"}


def test_api_rejects_empty_url():
    assert client.post("/predict", json={"url": ""}).status_code == 422
    assert client.post("/predict", json={"url": "   "}).status_code == 422


def test_risk_level_boundaries():
    assert risk_level(0.0) == "low"
    assert risk_level(WARN_THRESHOLD - 0.001) == "low"
    assert risk_level(WARN_THRESHOLD) == "medium"
    assert risk_level(BLOCK_THRESHOLD - 0.001) == "medium"
    assert risk_level(BLOCK_THRESHOLD) == "high"
    assert risk_level(1.0) == "high"


def test_risk_level_does_not_depend_on_the_request_threshold():
    a = predict_url("http://paypal-login.web.app/verify", threshold=0.0)
    b = predict_url("http://paypal-login.web.app/verify", threshold=1.0)
    assert a["risk_level"] == b["risk_level"] == risk_level(a["phishing_probability"])
