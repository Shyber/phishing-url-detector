# Phishing URL detector API (FastAPI + XGBoost on Set B)
#
# Build (from the repo root):   docker build -t phishing-api .
# Run:                          docker run --rm -p 8000:8000 phishing-api
# Docs:                         http://127.0.0.1:8000/docs
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# XGBoost needs the OpenMP runtime (libgomp). The slim image does not have it.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements-docker.txt .
RUN pip install --no-cache-dir -r requirements-docker.txt

# Only what the API needs: features, inference, API code and the trained model.
COPY src/features.py src/inference.py src/
COPY api/ api/
COPY models/xgb_set_b.json models/

RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
