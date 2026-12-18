"""Activity 8, 9 & 10: FastAPI application exposing 10-screen UI, REST APIs, batch scoring & campaigns."""

from __future__ import annotations

import csv
import io
import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.config import BASE_DIR, settings
from src.inference import load_model_bundle, predict_batch, predict_customer_churn
from src.storage import (
    count_customers,
    create_campaign,
    get_customer,
    get_db_counts,
    get_recent_predictions,
    init_db,
    list_campaigns,
    list_customers,
    log_prediction,
    update_campaign_status,
)

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger("customertech.api")

FRONTEND_DIST = BASE_DIR / "frontend" / "dist"
DOCS_DIR = BASE_DIR / "docs"


class CustomerPredictRequest(BaseModel):
    """Validated customer input schema for churn inference (FR-03 / FR-04)."""

    customer_id: Optional[str] = Field(default="AD-HOC", max_length=32)
    region: Literal["North", "South", "West", "East"] = "North"
    age_group: Literal["18-25", "26-35", "36-50", "51+"] = "26-35"
    subscription_tier: Literal["Basic", "Standard", "Premium"] = "Standard"
    contract_type: Literal["Month-to-Month", "One Year", "Two Year"] = "Month-to-Month"
    tenure_months: int = Field(..., ge=0, le=120)
    payment_method: Literal["UPI", "Auto-Debit Card", "Net Banking", "Manual Invoice"] = "UPI"
    auto_renewal: Literal["Yes", "No"] = "Yes"
    monthly_charges_inr: float = Field(..., gt=0, le=50000)
    total_charges_inr: Optional[float] = Field(default=None, ge=0, le=5000000)
    support_tickets_90d: int = Field(..., ge=0, le=50)
    avg_weekly_logins: Optional[float] = Field(default=5.0, ge=0, le=100)
    days_since_last_login: int = Field(..., ge=0, le=365)


class BatchPredictRequest(BaseModel):
    """Batch prediction payload containing validated customer profiles."""

    records: list[CustomerPredictRequest] = Field(..., min_length=1, max_length=500)


class CampaignCreateRequest(BaseModel):
    """Create a retention campaign intervention task."""

    customer_id: str = Field(..., min_length=1, max_length=32)
    playbook_title: str = Field(..., min_length=3, max_length=160)
    risk_tier: Literal["High", "Medium", "Low"]
    churn_probability: float = Field(..., ge=0.0, le=1.0)
    owner: str = Field(default="Retention Pod A", max_length=64)
    notes: str = Field(default="", max_length=500)


class CampaignStatusUpdate(BaseModel):
    """Update retention campaign workflow state."""

    status: Literal["Pending", "In Progress", "Retained", "Closed"]
    notes: Optional[str] = Field(default=None, max_length=500)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialise database and warm model cache on startup."""
    init_db()
    if settings.model_path.exists():
        load_model_bundle()
    logger.info("Started %s in %s mode", settings.app_name, settings.app_env)
    yield


app = FastAPI(
    title=settings.app_name,
    version="2.0.0",
    description="AI-Powered Customer Intelligence and Retention Platform (BCA-S6-MAJOR-AI-001)",
    lifespan=lifespan,
)

if settings.outputs_dir.exists():
    app.mount("/outputs", StaticFiles(directory=str(settings.outputs_dir)), name="outputs")
if DOCS_DIR.exists():
    app.mount("/docs-assets", StaticFiles(directory=str(DOCS_DIR)), name="docs-assets")
if (FRONTEND_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="frontend-assets")


@app.get("/", include_in_schema=False)
def serve_dashboard() -> FileResponse:
    """Serve the compiled React 18 MVI single-page application."""
    react_index = FRONTEND_DIST / "index.html"
    if not react_index.exists():
        raise HTTPException(status_code=404, detail="React production bundle not built.")
    return FileResponse(react_index)


@app.get("/health")
def health_check() -> dict:
    """Liveness and readiness probe for cloud-native monitoring (Activity 10)."""
    model_ready = settings.model_path.exists()
    db_ready = settings.db_path.exists()
    return {
        "status": "ok" if model_ready else "degraded",
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "model_loaded": model_ready,
        "database_ready": db_ready,
    }


@app.get("/api/analytics")
def get_analytics() -> dict:
    """Return exploratory KPIs, segment churn comparisons, and model metrics (FR-02)."""
    eda_file = settings.outputs_dir / "eda_summary.json"
    metrics_file = settings.outputs_dir / "model_metrics.json"
    if not eda_file.exists() or not metrics_file.exists():
        raise HTTPException(status_code=503, detail="Analytics artefacts not generated yet.")

    return {
        "eda": json.loads(eda_file.read_text()),
        "model": json.loads(metrics_file.read_text()),
    }


@app.get("/api/cohorts")
def get_cohorts() -> dict:
    """Return Tenure x Contract cohort churn heatmap and baseline revenue metrics."""
    eda_file = settings.outputs_dir / "eda_summary.json"
    if not eda_file.exists():
        raise HTTPException(status_code=503, detail="EDA summary not generated yet.")
    eda = json.loads(eda_file.read_text())
    return {
        "total_customers": eda["total_customers"],
        "churned_customers": eda["churned_customers"],
        "overall_churn_rate_pct": eda["overall_churn_rate_pct"],
        "monthly_revenue_at_risk_inr": eda["monthly_revenue_at_risk_inr"],
        "avg_monthly_charges_inr": eda["avg_monthly_charges_inr"],
        "cohort_matrix": eda.get("cohort_matrix", []),
        "contract_segments": eda["segments"]["contract_type"],
        "ticket_segments": eda["segments"]["ticket_band"],
    }


@app.get("/api/customers")
def fetch_customers(
    limit: int = Query(default=25, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    contract_type: Optional[str] = Query(default=None),
    subscription_tier: Optional[str] = Query(default=None),
    region: Optional[str] = Query(default=None),
    churned: Optional[int] = Query(default=None, ge=0, le=1),
    search: Optional[str] = Query(default=None),
) -> dict:
    """List anonymised CustomerTech India customer records from SQLite with filters (FR-01)."""
    init_db()
    rows = list_customers(
        limit=limit,
        offset=offset,
        contract_type=contract_type,
        subscription_tier=subscription_tier,
        region=region,
        churned=churned,
        search=search,
    )
    total_matching = count_customers(
        contract_type=contract_type,
        subscription_tier=subscription_tier,
        region=region,
        churned=churned,
        search=search,
    )
    return {
        "count": len(rows),
        "total_matching": total_matching,
        "offset": offset,
        "limit": limit,
        "customers": rows,
    }


@app.get("/api/customers/{customer_id}")
def fetch_customer_detail(customer_id: str) -> dict:
    """Retrieve a single customer profile by ID."""
    init_db()
    record = get_customer(customer_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_id}' not found.")
    return record


@app.post("/api/predict")
def predict_churn(payload: CustomerPredictRequest) -> dict:
    """Predict churn probability, risk tier, and retention actions (FR-03, FR-04, FR-05)."""
    init_db()
    data = payload.model_dump()
    if data.get("total_charges_inr") is None:
        data["total_charges_inr"] = round(data["monthly_charges_inr"] * max(data["tenure_months"], 1), 2)

    result = predict_customer_churn(data)
    log_id = log_prediction(data, result)
    result["log_id"] = log_id
    result["customer_id"] = data["customer_id"]
    return result


@app.post("/api/predict-batch")
def predict_churn_batch(payload: BatchPredictRequest) -> dict:
    """Score a JSON batch of customer records in one vectorised inference call."""
    records = [r.model_dump() for r in payload.records]
    return predict_batch(records)


@app.post("/api/predict-batch-csv")
async def predict_churn_batch_csv(file: UploadFile = File(...)) -> dict:
    """Parse an uploaded CSV file and batch-score up to 500 customer rows."""
    raw = await file.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="CSV file must be UTF-8 encoded.") from exc

    reader = csv.DictReader(io.StringIO(text))
    records = []
    for idx, row in enumerate(reader):
        if idx >= 500:
            break
        try:
            validated = CustomerPredictRequest(
                customer_id=row.get("customer_id") or f"CSV-{idx + 1}",
                region=row.get("region") or "North",
                age_group=row.get("age_group") or "26-35",
                subscription_tier=row.get("subscription_tier") or "Standard",
                contract_type=row.get("contract_type") or "Month-to-Month",
                tenure_months=int(float(row["tenure_months"])),
                payment_method=row.get("payment_method") or "UPI",
                auto_renewal=row.get("auto_renewal") or "Yes",
                monthly_charges_inr=float(row["monthly_charges_inr"]),
                total_charges_inr=(
                    float(row["total_charges_inr"])
                    if row.get("total_charges_inr") not in (None, "", "nan", "NaN")
                    else None
                ),
                support_tickets_90d=int(float(row.get("support_tickets_90d") or 0)),
                avg_weekly_logins=(
                    float(row["avg_weekly_logins"])
                    if row.get("avg_weekly_logins") not in (None, "", "nan", "NaN")
                    else 5.0
                ),
                days_since_last_login=int(float(row.get("days_since_last_login") or 7)),
            )
            records.append(validated.model_dump())
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid CSV row {idx + 1}: {exc}") from exc

    if not records:
        raise HTTPException(status_code=400, detail="Uploaded CSV contains no data rows.")
    return predict_batch(records)


@app.get("/api/predictions")
def recent_predictions(limit: int = Query(default=20, ge=1, le=100)) -> dict:
    """Return recent persisted prediction audit logs (FR-05)."""
    init_db()
    logs = get_recent_predictions(limit=limit)
    return {"count": len(logs), "predictions": logs}


@app.get("/api/campaigns")
def get_campaigns(status: Optional[str] = Query(default=None)) -> dict:
    """List retention intervention campaigns tracked in SQLite."""
    init_db()
    items = list_campaigns(status=status)
    return {"count": len(items), "campaigns": items}


@app.post("/api/campaigns", status_code=201)
def add_campaign(payload: CampaignCreateRequest) -> dict:
    """Create a retention campaign assignment from a scored customer."""
    init_db()
    return create_campaign(payload.model_dump())


@app.patch("/api/campaigns/{campaign_id}")
def patch_campaign(campaign_id: int, payload: CampaignStatusUpdate) -> dict:
    """Update workflow status for an active retention campaign."""
    init_db()
    updated = update_campaign_status(campaign_id, payload.status, payload.notes)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Campaign '{campaign_id}' not found.")
    return updated


@app.get("/api/ops-status")
def ops_status() -> dict:
    """Return safe operational metadata, config thresholds, and test report for Cloud Ops screen."""
    init_db()
    test_file = settings.outputs_dir / "test_report.txt"
    test_log = test_file.read_text() if test_file.exists() else "Test report not generated yet."
    return {
        "health": health_check(),
        "config": {
            "app_name": settings.app_name,
            "app_env": settings.app_env,
            "app_port": settings.app_port,
            "log_level": settings.log_level,
            "high_risk_threshold": settings.high_risk_threshold,
            "medium_risk_threshold": settings.medium_risk_threshold,
            "model_path": str(settings.model_path.name),
            "db_path": str(settings.db_path.name),
            "api_auth_secret": "***MASKED***",
        },
        "db_counts": get_db_counts(),
        "container_files": {
            "dockerfile": (BASE_DIR / "Dockerfile").exists(),
            "docker_compose": (BASE_DIR / "docker-compose.yml").exists(),
            "env_example": (BASE_DIR / ".env.example").exists(),
        },
        "test_report": test_log,
    }
