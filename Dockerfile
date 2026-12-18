# Multi-stage Cloud-Native Container Build: React MVI Frontend + FastAPI ML Service
FROM node:20-alpine AS frontend-builder

WORKDIR /build
COPY frontend/package*.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    APP_PORT=8000 \
    MODEL_PATH=/app/models/churn_model.joblib \
    DB_PATH=/app/data/retention.db \
    DATA_PATH=/app/data/customertech_churn.csv

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY app/ ./app/
COPY outputs/test_report.txt ./outputs/test_report.txt
COPY docs/architecture_diagram.png ./docs/architecture_diagram.png
COPY data/customertech_churn.csv ./data/customertech_churn.csv
COPY --from=frontend-builder /build/dist ./frontend/dist

RUN MPLCONFIGDIR=/tmp/mpl python -m src.eda && MPLCONFIGDIR=/tmp/mpl python -m src.train \
    && useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD sh -c "python -c \"import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '8000') + '/health')\"" || exit 1

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
