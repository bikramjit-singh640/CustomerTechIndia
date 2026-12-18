"""Activity 11: Automated functional tests validating 10-screen APIs, ML inference, DB & security."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

from app.main import app
from src.config import settings
from src.features import EXCLUDED_COLUMNS, prepare_feature_matrix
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
    """Verify FR-02 exploratory KPIs, region segments, cohorts, and model metrics."""
    resp = client.get("/api/analytics")
    assert resp.status_code == 200
    data = resp.json()
    assert data["eda"]["total_customers"] == 1500
    assert len(data["eda"]["segments"]["region"]) == 4
    assert data["model"]["selected_metrics"]["f1_score"] > 0.50

    cohort_resp = client.get("/api/cohorts")
    assert cohort_resp.status_code == 200
    cohorts = cohort_resp.json()
    assert len(cohorts["cohort_matrix"]) == 12


def test_03_high_risk_customer_prediction_and_retention_actions() -> None:
    """Verify FR-03 & FR-04: high-risk customer triggers High risk and tailored actions."""
    payload = {
        "customer_id": "TEST-HIGH-01",
        "region": "North",
        "age_group": "26-35",
        "subscription_tier": "Basic",
        "contract_type": "Month-to-Month",
        "tenure_months": 2,
        "payment_method": "Manual Invoice",
        "auto_renewal": "No",
        "monthly_charges_inr": 650.0,
        "support_tickets_90d": 5,
        "avg_weekly_logins": 1.2,
        "days_since_last_login": 35,
    }
    resp = client.post("/api/predict", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["risk_tier"] == "High"
    assert body["churn_probability"] >= settings.high_risk_threshold
    assert len(body["recommended_actions"]) >= 3
    assert body["log_id"] >= 1


def test_04_low_risk_loyal_customer_prediction() -> None:
    """Verify FR-03: loyal multi-year engaged customer scores Low risk."""
    payload = {
        "customer_id": "TEST-LOW-01",
        "region": "South",
        "age_group": "36-50",
        "subscription_tier": "Premium",
        "contract_type": "Two Year",
        "tenure_months": 48,
        "payment_method": "Auto-Debit Card",
        "auto_renewal": "Yes",
        "monthly_charges_inr": 2450.0,
        "support_tickets_90d": 0,
        "avg_weekly_logins": 14.5,
        "days_since_last_login": 1,
    }
    resp = client.post("/api/predict", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["risk_tier"] == "Low"
    assert body["churn_probability"] < settings.medium_risk_threshold


def test_05_invalid_input_rejected_with_422() -> None:
    """Verify input validation rejects negative tenure and non-positive charges."""
    bad_payload = {
        "customer_id": "TEST-BAD-01",
        "contract_type": "Month-to-Month",
        "tenure_months": -5,
        "monthly_charges_inr": 0,
        "support_tickets_90d": 1,
        "days_since_last_login": 5,
    }
    resp = client.post("/api/predict", json=bad_payload)
    assert resp.status_code == 422


def test_06_customers_filtered_pagination_and_audit_log() -> None:
    """Verify FR-01 & FR-05: paginated filtered customer directory and audit log."""
    cust_resp = client.get("/api/customers?limit=10&offset=0&contract_type=Month-to-Month")
    assert cust_resp.status_code == 200
    cust_data = cust_resp.json()
    assert cust_data["count"] == 10
    assert cust_data["total_matching"] == 812
    assert all(c["contract_type"] == "Month-to-Month" for c in cust_data["customers"])

    first_id = cust_data["customers"][0]["customer_id"]
    detail_resp = client.get(f"/api/customers/{first_id}")
    assert detail_resp.status_code == 200
    assert detail_resp.json()["customer_id"] == first_id

    logs_resp = client.get("/api/predictions?limit=5")
    assert logs_resp.status_code == 200
    assert logs_resp.json()["count"] >= 1


def test_07_leakage_columns_excluded_from_model_matrix() -> None:
    """Verify Activity 5 leakage prevention excludes customer_id and exit_survey_sent."""
    df = pd.read_csv(Path(settings.data_path))
    X = prepare_feature_matrix(df)
    for col in EXCLUDED_COLUMNS + ["churned"]:
        assert col not in X.columns


def test_08_batch_json_and_csv_scoring() -> None:
    """Verify vectorised batch prediction endpoints score JSON and uploaded CSV inputs."""
    batch_payload = {
        "records": [
            {
                "customer_id": "BATCH-1",
                "contract_type": "Month-to-Month",
                "tenure_months": 2,
                "monthly_charges_inr": 650.0,
                "support_tickets_90d": 4,
                "days_since_last_login": 30,
                "payment_method": "Manual Invoice",
                "auto_renewal": "No",
            },
            {
                "customer_id": "BATCH-2",
                "contract_type": "Two Year",
                "subscription_tier": "Premium",
                "tenure_months": 52,
                "monthly_charges_inr": 2500.0,
                "total_charges_inr": None,
                "support_tickets_90d": 0,
                "avg_weekly_logins": None,
                "days_since_last_login": 2,
                "payment_method": "Auto-Debit Card",
                "auto_renewal": "Yes",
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
        "customer_id,region,age_group,subscription_tier,contract_type,tenure_months,"
        "payment_method,auto_renewal,monthly_charges_inr,support_tickets_90d,avg_weekly_logins,days_since_last_login\n"
        "CSV-101,North,26-35,Basic,Month-to-Month,3,Manual Invoice,No,599,4,1.5,32\n"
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
            "playbook_title": "15% Loyalty Discount -> 1-Year Upgrade",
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
        json={"status": "Retained", "notes": "Upgraded to 1-Year plan"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "Retained"

    list_resp = client.get("/api/campaigns?status=Retained")
    assert list_resp.status_code == 200
    assert any(c["id"] == camp_id for c in list_resp.json()["campaigns"])


def test_10_ops_status_masks_secrets_and_serves_ui() -> None:
    """Verify Activity 10 ops metadata masks secret values and UI root renders cleanly."""
    ops_resp = client.get("/api/ops-status")
    assert ops_resp.status_code == 200
    ops = ops_resp.json()
    assert ops["config"]["api_auth_secret"] == "***MASKED***"
    assert ops["container_files"]["dockerfile"] is True

    ui_resp = client.get("/")
    assert ui_resp.status_code == 200
    assert "CustomerTech India" in ui_resp.text
