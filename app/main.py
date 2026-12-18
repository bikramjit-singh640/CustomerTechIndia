"""Activity 8, 9 & 10: FastAPI service aligned strictly to the official Data Dictionary."""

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
    """Validated customer input schema matching the 14 Data Dictionary feature fields."""

    Customer_ID: Optional[str] = Field(default="AD-HOC", max_length=32)
    Age_Group: Literal["18-25", "26-35", "36-50", "51+"] = "26-35"
    Region: Literal["North", "South", "West", "East"] = "North"
    Customer_Segment: Literal["Retail", "SMB", "Enterprise"] = "Retail"
    Tenure_Months: int = Field(..., ge=0, le=120)
    Monthly_Spend_INR: float = Field(..., gt=0, le=100000)
    Transactions_90D: int = Field(..., ge=0, le=500)
    Support_Tickets_90D: int = Field(..., ge=0, le=100)
    Avg_Response_Hours: Optional[float] = Field(default=12.0, ge=0, le=240)
    Satisfaction_Score: Optional[float] = Field(default=3.0, ge=1, le=5)
    App_Logins_30D: int = Field(..., ge=0, le=500)
    Days_Since_Last_Purchase: int = Field(..., ge=0, le=365)
    Discount_Usage_Pct: Optional[float] = Field(default=20.0, ge=0, le=100)
    Payment_Failures_90D: int = Field(..., ge=0, le=50)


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
    if settings.model_path.exists() or settings.data_path.exists():
        load_model_bundle()
    logger.info("Started %s in %s mode", settings.app_name, settings.app_env)
    yield


app = FastAPI(
    title=settings.app_name,
    version="2.2.0",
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
    """Return exploratory KPIs, segment churn comparisons, and model metrics (FR-01 / FR-02)."""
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
    """Return Tenure x Customer_Segment cohort churn heatmap and baseline revenue metrics."""
    eda_file = settings.outputs_dir / "eda_summary.json"
    if not eda_file.exists():
        raise HTTPException(status_code=503, detail="EDA summary not generated yet.")
    eda = json.loads(eda_file.read_text())
    return {
        "total_customers": eda["total_customers"],
        "churned_customers": eda["churned_customers"],
        "overall_churn_rate_pct": eda["overall_churn_rate_pct"],
        "monthly_revenue_at_risk_inr": eda["monthly_revenue_at_risk_inr"],
        "avg_monthly_spend_inr": eda["avg_monthly_spend_inr"],
        "cohort_matrix": eda.get("cohort_matrix", []),
        "customer_segments": eda["segments"]["customer_segment"],
        "ticket_segments": eda["segments"]["ticket_band"],
    }


@app.get("/api/customers")
def fetch_customers(
    limit: int = Query(default=25, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    customer_segment: Optional[str] = Query(default=None),
    region: Optional[str] = Query(default=None),
    age_group: Optional[str] = Query(default=None),
    churned: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
) -> dict:
    """List anonymised CustomerTech India customer records from SQLite with filters."""
    init_db()
    rows = list_customers(
        limit=limit,
        offset=offset,
        customer_segment=customer_segment,
        region=region,
        age_group=age_group,
        churned=churned,
        search=search,
    )
    total_matching = count_customers(
        customer_segment=customer_segment,
        region=region,
        age_group=age_group,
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
    """Retrieve a single customer profile by Customer_ID."""
    init_db()
    record = get_customer(customer_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_id}' not found.")
    return record


@app.post("/api/predict")
def predict_churn(payload: CustomerPredictRequest) -> dict:
    """Predict churn probability, risk tier, and retention actions (FR-02, FR-03)."""
    init_db()
    data = payload.model_dump()
    result = predict_customer_churn(data)
    log_id = log_prediction(data, result)
    result["log_id"] = log_id
    result["Customer_ID"] = data["Customer_ID"]
    return result


@app.post("/api/predict-batch")
def predict_churn_batch(payload: BatchPredictRequest) -> dict:
    """Score a JSON batch of customer records in one vectorised inference call."""
    records = [r.model_dump() for r in payload.records]
    return predict_batch(records)


@app.post("/api/predict-batch-csv")
async def predict_churn_batch_csv(file: UploadFile = File(...)) -> dict:
    """Parse an uploaded CSV matching Data Dictionary columns and batch-score up to 500 rows."""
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
            def _opt_float(val, default):
                return float(val) if val not in (None, "", "nan", "NaN") else default

            validated = CustomerPredictRequest(
                Customer_ID=row.get("Customer_ID") or f"CSV-{idx + 1}",
                Age_Group=row.get("Age_Group") or "26-35",
                Region=row.get("Region") or "North",
                Customer_Segment=row.get("Customer_Segment") or "Retail",
                Tenure_Months=int(float(row["Tenure_Months"])),
                Monthly_Spend_INR=float(row["Monthly_Spend_INR"]),
                Transactions_90D=int(float(row.get("Transactions_90D") or 5)),
                Support_Tickets_90D=int(float(row.get("Support_Tickets_90D") or 0)),
                Avg_Response_Hours=_opt_float(row.get("Avg_Response_Hours"), 12.0),
                Satisfaction_Score=_opt_float(row.get("Satisfaction_Score"), 3.0),
                App_Logins_30D=int(float(row.get("App_Logins_30D") or 10)),
                Days_Since_Last_Purchase=int(float(row.get("Days_Since_Last_Purchase") or 15)),
                Discount_Usage_Pct=_opt_float(row.get("Discount_Usage_Pct"), 20.0),
                Payment_Failures_90D=int(float(row.get("Payment_Failures_90D") or 0)),
            )
            records.append(validated.model_dump())
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid CSV row {idx + 1}: {exc}") from exc

    if not records:
        raise HTTPException(status_code=400, detail="Uploaded CSV contains no data rows.")
    return predict_batch(records)


@app.get("/api/predictions")
def recent_predictions(limit: int = Query(default=20, ge=1, le=100)) -> dict:
    """Return recent persisted prediction audit logs."""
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
            "render_yaml": (BASE_DIR / "render.yaml").exists(),
        },
        "test_report": test_log,
    }
