# Requirements Engineering, Traceability & Test Evidence (`BCA-S6-MAJOR-AI-001`)

**Student:** Bikramjit Singh (`O24BCA160134`) | **Program:** BCA / 2024 | **Date:** 18-12-2026  
**Official Evidence Workbook:** `docs/BCA-S6-MAJOR-AI-001_Evidence_Tracker.xlsx` | **Schema:** `docs/Data_Dictionary.xlsx`

---

## 1. Functional Requirements (Observable System Behaviour)

| Req ID | Requirement Name | Observable System Behaviour | Implemented Component |
| :--- | :--- | :--- | :--- |
| **FR-01** | Core Customer KPIs & Directory (`LMS Req`) | When Screens 01–04 load (`GET /api/analytics`, `GET /api/cohorts`, `GET /api/customers`), the dashboard displays Total Customers (`1,500`), Churned (`870` / `58.0%`), Avg Monthly Spend (`INR 2,336.49`), Monthly Revenue at Risk (`INR 1,352,093.18`), segment breakdowns (`Customer_Segment`, `Satisfaction_Score`, `Tenure_Months`, `Support_Tickets_90D`, `Payment_Failures_90D`, `Region`, `Age_Group`), and filterable SQLite customer profiles with 360° drawer (`404` on unknown IDs). | `src/eda.py`, `src/storage.py`, `app/main.py`, `frontend/src/screens/` |
| **FR-02** | Customer Attribute Ingestion (`LMS Req`) | When single (`POST /api/predict`) or batch (`POST /api/predict-batch`, `POST /api/predict-batch-csv`) scoring is invoked, Pydantic accepts and validates all 14 Data Dictionary feature inputs (`Customer_ID`, `Age_Group`, `Region`, `Customer_Segment`, `Tenure_Months`, `Monthly_Spend_INR`, `Transactions_90D`, `Support_Tickets_90D`, `Avg_Response_Hours`, `Satisfaction_Score`, `App_Logins_30D`, `Days_Since_Last_Purchase`, `Discount_Usage_Pct`, `Payment_Failures_90D`) and rejects invalid ranges with HTTP `422`. | `app/main.py`, `src/features.py`, `SimulatorScreen.jsx`, `BatchScoringScreen.jsx` |
| **FR-03** | Churn-Risk Output & Retention Playbooks (`LMS Req`) | For every valid scoring request, the cached `RandomForestClassifier` pipeline (`models/churn_model.joblib`) outputs churn probability (`0–100%`), predicted `Churned` label (`Yes`/`No`), risk tier (`High >= 0.65`, `Medium 0.35–0.64`, `Low < 0.35`), top risk drivers, and prioritised retention actions (`src/retention.py`), while logging predictions and tracking campaigns in SQLite (`CRUD /api/campaigns`). | `src/inference.py`, `src/retention.py`, `src/storage.py`, `app/main.py` |

---

## 2. Non-Functional Requirements

| Req ID | Category | Specification & Business Importance |
| :--- | :--- | :--- |
| **NFR-01** | Reliability & Responsiveness (`LMS Req`) | Serialised `.joblib` ML pipeline warms in memory during FastAPI lifespan startup; indexed SQLite queries and vectorised `DataFrame` inference serve interactive dashboard requests and batch scoring reliably in local, Docker, and Render cloud deployments (`/health` returns HTTP `200 OK`). |
| **NFR-02** | Privacy & PII Protection (`LMS Req`) | Uses strictly anonymised `Customer_ID` (`CTI-10001..CTI-11500`) and banded `Age_Group` (`18-25`, `26-35`, `36-50`, `51+`) per `docs/Data_Dictionary.xlsx` with zero names, emails, phones, or addresses; secrets stay in `.env`, `API_AUTH_SECRET` is masked as `***MASKED***` in `/api/ops-status`, and `Dockerfile` runs as non-root `appuser`. |
| **NFR-03** | Modularity & Portability | Separates React 18 MVI frontend (`frontend/src/mvi/`), FastAPI routes (`app/main.py`), ML preprocessing/training/inference (`src/features.py`, `src/train.py`, `src/inference.py`), retention rules (`src/retention.py`), and SQLite storage (`src/storage.py`) in multi-stage `Dockerfile` + `render.yaml`. |

---

## 3. Functional Test Matrix & Execution Log (`tests/test_platform.py`)

Executed via `.venv/bin/pytest -v tests/test_platform.py` — **10 passed in 1.96s** (`outputs/test_report.txt`).

| Test ID | Module | Test Scenario | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | API Health & DB | `GET /health` liveness & readiness probe | HTTP 200; `status="ok"`, `model_loaded=True`, `database_ready=True` | HTTP 200; model & DB true | **PASS** |
| **TC-02** | Analytics & Cohorts | `GET /api/analytics` & `GET /api/cohorts` | HTTP 200; 1,500 customers, 4 regions, 3 `Customer_Segment`s, 12 cohort cells, `F1 > 0.50` | HTTP 200; `churn_rate=58.0%`, `F1=0.8300`, 12 cohort cells | **PASS** |
| **TC-03** | Single Predict (High) | `POST /api/predict` for high-risk Retail profile (`Tenure_Months=2`, `Support_Tickets_90D=6`, `Satisfaction_Score=1.5`, `Payment_Failures_90D=2`) | HTTP 200; `risk_tier="High"` (`>= 0.65`), `predicted_churn="Yes"`, `>= 3` retention actions, `log_id >= 1` | HTTP 200; High risk & SQLite audit log returned | **PASS** |
| **TC-04** | Single Predict (Low) | `POST /api/predict` for loyal 48m Enterprise profile (`Satisfaction_Score=4.9`, 0 tickets, 0 failures) | HTTP 200; `risk_tier="Low"` (`< 0.35`), `predicted_churn="No"` | HTTP 200; Low risk returned | **PASS** |
| **TC-05** | Input Validation | `POST /api/predict` with `Tenure_Months=-5` and `Monthly_Spend_INR=0` | HTTP 422 Unprocessable Entity validation error | HTTP 422 returned | **PASS** |
| **TC-06** | Directory & Audit Log | `GET /api/customers?customer_segment=Retail`, `/api/customers/{Customer_ID}`, `/api/predictions` | HTTP 200; 10 paged Retail records (`756` total matching), single lookup & audit log OK | HTTP 200 across all 3 endpoints | **PASS** |
| **TC-07** | Leakage Prevention | `prepare_feature_matrix` column exclusion check | Strictly 13 predictors; `Customer_ID` and `Churned` excluded | Exclusion confirmed cleanly | **PASS** |
| **TC-08** | Batch JSON & CSV | `POST /api/predict-batch` (JSON with `None` in optional numerics) & `POST /api/predict-batch-csv` | HTTP 200; median imputation handles nulls and returns High/Low risk tiers | JSON (2 rows) & CSV (1 row) scored cleanly | **PASS** |
| **TC-09** | Retention Playbooks | `POST /api/campaigns`, `PATCH /api/campaigns/{id}`, `GET /api/campaigns` | HTTP 201 create, HTTP 200 transition to `Retained`, filtered list match | All 3 campaign operations succeeded | **PASS** |
| **TC-10** | Ops Security & UI | `GET /api/ops-status` & `GET /` React MVI SPA verification | Secrets masked (`***MASKED***`), container flags true, React MVI SPA served | Verified masked secrets & React SPA | **PASS** |

---

## 4. Defects / Limitations Revealed During Testing & Resolution

1. **Missing Numeric Attributes & Schema Drift Guard:**
   - *Observation:* Raw profiling confirmed realistic missingness in `Satisfaction_Score` (36 rows), `Avg_Response_Hours` (26 rows), and `Discount_Usage_Pct` (21 rows). Existing local SQLite files from earlier prototype iterations would conflict unless migrated automatically on startup.
   - *Resolution:* Configured `SimpleImputer(strategy="median")` inside `ColumnTransformer` (`src/features.py`), added `None`/`NaN`-safe checks in `src/retention.py`, added `python-multipart` for CSV upload parsing, and updated `src/storage.py` (`init_db`) to detect and rebuild non-matching local tables cleanly against the 15-column `Data Dictionary`.
2. **Model Precision/Recall Balance & Academic Boundaries:**
   - *Observation:* `RandomForestClassifier` achieved `80.33%` Accuracy, `83.24%` Precision (`29` FP), `82.76%` Recall (`144` TP, `30` FN), and `0.8300` F1-score (`0.8676` ROC-AUC) across `n=300` holdout records.
   - *Documented Limitation:* Generated churn probabilities are academic decision-support estimates derived from an anonymised synthetic snapshot (`1,500` records, `58.0%` baseline churn) rather than live CRM production streams, and cannot guarantee individual retention outcomes.
