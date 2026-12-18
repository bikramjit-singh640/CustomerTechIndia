"""Activity 11: Automated functional tests validating Data Dictionary APIs, ML inference, DB & security."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

from app.main import app
from src.config import settings
from src.features import EXCLUDED_COLUMNS, TARGET_COLUMN, encode_target, prepare_feature_matrix
from src.storage import init_db

client = TestClient(app)


def test_01_health_endpoint_ok() -> None:
    """Verify service liveness and readiness probe reports healthy state."""
    init_db()
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True
    assert body["database_ready"] is True


def test_02_analytics_and_cohorts_endpoints() -> None:
    """Verify exploratory KPIs, Data Dictionary segments, cohort matrix, and model metrics."""
    resp = client.get("/api/analytics")
    assert resp.status_code == 200
    data = resp.json()
    assert data["eda"]["total_customers"] == 1500
    assert len(data["eda"]["segments"]["region"]) == 4
    assert len(data["eda"]["segments"]["customer_segment"]) == 3
    assert data["model"]["selected_metrics"]["f1_score"] > 0.50

    cohort_resp = client.get("/api/cohorts")
    assert cohort_resp.status_code == 200
    cohorts = cohort_resp.json()
    assert len(cohorts["cohort_matrix"]) == 12


def test_03_high_risk_customer_prediction_and_retention_actions() -> None:
    """Verify high-risk Retail profile triggers High risk tier and tailored retention actions."""
    payload = {
        "Customer_ID": "TEST-HIGH-01",
        "Age_Group": "26-35",
        "Region": "North",
        "Customer_Segment": "Retail",
        "Tenure_Months": 2,
        "Monthly_Spend_INR": 499.0,
        "Transactions_90D": 1,
        "Support_Tickets_90D": 6,
        "Avg_Response_Hours": 42.0,
        "Satisfaction_Score": 1.5,
        "App_Logins_30D": 1,
        "Days_Since_Last_Purchase": 48,
        "Discount_Usage_Pct": 55.0,
        "Payment_Failures_90D": 2,
    }
    resp = client.post("/api/predict", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["risk_tier"] == "High"
    assert body["predicted_churn"] == "Yes"
    assert body["churn_probability"] >= settings.high_risk_threshold
    assert len(body["recommended_actions"]) >= 3
    assert body["log_id"] >= 1
    assert body["Customer_ID"] == "TEST-HIGH-01"


def test_04_low_risk_loyal_customer_prediction() -> None:
    """Verify loyal multi-year Enterprise engaged customer scores Low risk."""
    payload = {
        "Customer_ID": "TEST-LOW-01",
        "Age_Group": "36-50",
        "Region": "South",
        "Customer_Segment": "Enterprise",
        "Tenure_Months": 48,
        "Monthly_Spend_INR": 6500.0,
        "Transactions_90D": 28,
        "Support_Tickets_90D": 0,
        "Avg_Response_Hours": 2.0,
        "Satisfaction_Score": 4.9,
        "App_Logins_30D": 35,
        "Days_Since_Last_Purchase": 2,
        "Discount_Usage_Pct": 5.0,
        "Payment_Failures_90D": 0,
    }
    resp = client.post("/api/predict", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["risk_tier"] == "Low"
    assert body["predicted_churn"] == "No"
    assert body["churn_probability"] < settings.medium_risk_threshold


def test_05_invalid_input_rejected_with_422() -> None:
    """Verify input validation rejects negative tenure and non-positive spend."""
    bad_payload = {
        "Customer_ID": "TEST-BAD-01",
        "Tenure_Months": -5,
        "Monthly_Spend_INR": 0,
        "Transactions_90D": 1,
        "Support_Tickets_90D": 1,
        "App_Logins_30D": 5,
        "Days_Since_Last_Purchase": 5,
        "Payment_Failures_90D": 0,
    }
    resp = client.post("/api/predict", json=bad_payload)
    assert resp.status_code == 422


def test_06_customers_filtered_pagination_and_audit_log() -> None:
    """Verify paginated filtered customer directory (Retail segment) and prediction audit log."""
    cust_resp = client.get("/api/customers?limit=10&offset=0&customer_segment=Retail")
    assert cust_resp.status_code == 200
    cust_data = cust_resp.json()
    assert cust_data["count"] == 10
    assert cust_data["total_matching"] == 756
    assert all(c["Customer_Segment"] == "Retail" for c in cust_data["customers"])

    first_id = cust_data["customers"][0]["Customer_ID"]
    detail_resp = client.get(f"/api/customers/{first_id}")
    assert detail_resp.status_code == 200
    assert detail_resp.json()["Customer_ID"] == first_id

    logs_resp = client.get("/api/predictions?limit=5")
    assert logs_resp.status_code == 200
    assert logs_resp.json()["count"] >= 1


def test_07_leakage_columns_excluded_from_model_matrix() -> None:
    """Verify feature pipeline excludes Customer_ID/Churned and handles pandas string dtypes."""
    df = pd.read_csv(Path(settings.data_path))
    X = prepare_feature_matrix(df)
    for col in EXCLUDED_COLUMNS + [TARGET_COLUMN]:
        assert col not in X.columns
    assert len(X.columns) == 13
    assert encode_target(pd.Series(["Yes", "No", "Yes"], dtype="string")).tolist() == [1, 0, 1]


def test_08_batch_json_and_csv_scoring() -> None:
    """Verify vectorised batch prediction handles JSON, null imputation, and CSV uploads."""
    batch_payload = {
        "records": [
            {
                "Customer_ID": "BATCH-1",
                "Age_Group": "18-25",
                "Region": "East",
                "Customer_Segment": "Retail",
                "Tenure_Months": 2,
                "Monthly_Spend_INR": 480.0,
                "Transactions_90D": 1,
                "Support_Tickets_90D": 5,
                "Avg_Response_Hours": None,
                "Satisfaction_Score": None,
                "App_Logins_30D": 1,
                "Days_Since_Last_Purchase": 45,
                "Discount_Usage_Pct": None,
                "Payment_Failures_90D": 2,
            },
            {
                "Customer_ID": "BATCH-2",
                "Age_Group": "36-50",
                "Region": "West",
                "Customer_Segment": "Enterprise",
                "Tenure_Months": 52,
                "Monthly_Spend_INR": 6800.0,
                "Transactions_90D": 30,
                "Support_Tickets_90D": 0,
                "Avg_Response_Hours": 1.8,
                "Satisfaction_Score": 5.0,
                "App_Logins_30D": 40,
                "Days_Since_Last_Purchase": 2,
                "Discount_Usage_Pct": 6.0,
                "Payment_Failures_90D": 0,
            },
        ]
    }
    resp = client.post("/api/predict-batch", json=batch_payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_scored"] == 2
    assert body["results"][0]["risk_tier"] == "High"
    assert body["results"][1]["risk_tier"] == "Low"

    csv_content = (
        "Customer_ID,Age_Group,Region,Customer_Segment,Tenure_Months,Monthly_Spend_INR,"
        "Transactions_90D,Support_Tickets_90D,Avg_Response_Hours,Satisfaction_Score,"
        "App_Logins_30D,Days_Since_Last_Purchase,Discount_Usage_Pct,Payment_Failures_90D\n"
        "CSV-101,26-35,North,Retail,3,520,2,4,30.0,1.5,2,36,48.0,2\n"
    )
    csv_resp = client.post(
        "/api/predict-batch-csv",
        files={"file": ("sample.csv", csv_content.encode("utf-8"), "text/csv")},
    )
    assert csv_resp.status_code == 200
    assert csv_resp.json()["total_scored"] == 1


def test_09_retention_campaigns_workflow_crud() -> None:
    """Verify Retention Playbooks create, list, and status transition workflow."""
    create_resp = client.post(
        "/api/campaigns",
        json={
            "customer_id": "CTI-10025",
            "playbook_title": "15% Loyalty Discount -> Priority SLA Upgrade",
            "risk_tier": "High",
            "churn_probability": 0.84,
            "owner": "Retention Pod B",
            "notes": "Automated test campaign",
        },
    )
    assert create_resp.status_code == 201
    camp_id = create_resp.json()["id"]

    patch_resp = client.patch(
        f"/api/campaigns/{camp_id}",
        json={"status": "Retained", "notes": "Resolved payment and SLA issues"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "Retained"

    list_resp = client.get("/api/campaigns?status=Retained")
    assert list_resp.status_code == 200
    assert any(c["id"] == camp_id for c in list_resp.json()["campaigns"])


def test_10_ops_status_masks_secrets_and_serves_ui() -> None:
    """Verify operational metadata masks secret values and React UI serves cleanly."""
    ops_resp = client.get("/api/ops-status")
    assert ops_resp.status_code == 200
    ops = ops_resp.json()
    assert ops["config"]["api_auth_secret"] == "***MASKED***"
    assert ops["container_files"]["dockerfile"] is True

    ui_resp = client.get("/")
    assert ui_resp.status_code == 200
    assert "CustomerTech India" in ui_resp.text
