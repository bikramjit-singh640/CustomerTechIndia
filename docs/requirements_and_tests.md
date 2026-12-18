# Requirements Engineering, Traceability & Test Evidence (`BCA-S6-MAJOR-AI-001`)

**Student:** Bikramjit Singh (`O24BCA160134`) | **Program:** BCA / 2024 | **Date:** 18-12-2026

---

## 1. Functional Requirements (Observable System Behaviour)

| Req ID | Requirement Name | Observable System Behaviour | Implemented Component |
| :--- | :--- | :--- | :--- |
| **FR-01** | Customer Profile Ingestion, Search & Pagination | When `GET /api/customers` or `GET /api/customers/{id}` is called (or searched/filtered in Screen 02 Customer Directory), the React MVI store queries SQLite (`customers` table) with filters/pagination and displays structured attributes in the 360° drawer, or HTTP 404 if unknown. | `src/storage.py`, `app/main.py`, `frontend/src/screens/CustomersScreen.jsx` |
| **FR-02** | Exploratory Churn KPIs, Segments & Cohort Analytics | When Screens 01, 03, or 04 load (`GET /api/analytics`, `GET /api/cohorts`), the system serves total customers (`1,500`), overall churn rate (`29.27%`), monthly revenue at risk (`INR 506,629.22`), 7 segment breakdowns, Tenure × Contract cohort heatmap, and ROI projections. | `src/eda.py`, `outputs/eda_summary.json`, `app/main.py` |
| **FR-03** | Real-Time Single & Vectorised Batch Churn Scoring | When valid profiles are submitted to `POST /api/predict` (Screen 05) or `POST /api/predict-batch` / `POST /api/predict-batch-csv` (Screen 06), Pydantic validates fields and the persisted `LogisticRegression` pipeline returns probability, predicted label, and `risk_tier` (`High` / `Medium` / `Low`). | `app/main.py`, `src/inference.py`, `models/churn_model.joblib` |
| **FR-04** | Retention Playbooks & Campaign Tracking | Every prediction generates prioritised `recommended_actions` (`src/retention.py`); users can assign actions to SQLite `retention_campaigns` and update statuses (`Pending` → `In Progress` → `Retained`) in Screen 07 (`CRUD /api/campaigns`). | `src/retention.py`, `src/storage.py`, `app/main.py` |
| **FR-05** | Prediction Audit Logging, Guardrails & Ops Visibility | Every `POST /api/predict` call persists an audit row in SQLite `prediction_logs`; invalid inputs return HTTP `422`; Screen 10 (`/api/ops-status`) displays masked configuration, `/health`, and test execution evidence. | `src/storage.py`, `app/main.py` |

---

## 2. Non-Functional Requirements

| Req ID | Category | Specification & Business Importance |
| :--- | :--- | :--- |
| **NFR-01** | Performance & Responsiveness | REST endpoints cache the serialised `.joblib` pipeline in memory (`load_model_bundle`) and use vectorised batch DataFrame inference for sub-second dashboard scoring. |
| **NFR-02** | Security, Privacy & Configuration | Customer records use anonymised IDs (`CTI-10001+`), runtime secrets/thresholds are loaded from environment variables (`.env.example`, `src/config.py`) and masked in `/api/ops-status`, and Docker runs as non-root `appuser`. |
| **NFR-03** | Maintainability & Portability | React 18 MVI frontend (`frontend/src/mvi/`, 11 screen components), FastAPI endpoints (`app/main.py`), ML inference/retention rules (`src/inference.py`, `src/retention.py`), and SQLite persistence (`src/storage.py`) are cleanly modularised and packaged via multi-stage `Dockerfile`. |

---

## 3. Functional Test Matrix & Execution Log (`tests/test_platform.py`)

Executed via `.venv/bin/pytest -v tests/test_platform.py` — **10 passed in 1.57s** (`outputs/test_report.txt`).

| Test ID | Mapped Req | Test Case Summary | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | NFR-03 / Ops | `GET /health` liveness & readiness probe | HTTP 200; `status="ok"`, `model_loaded=true`, `database_ready=true` | HTTP 200; `status="ok"`, model & DB true | **PASS** |
| **TC-02** | FR-02 | `GET /api/analytics` & `GET /api/cohorts` | HTTP 200; 1,500 customers, 4 regions, 12 cohort cells, F1 > 0.50 | HTTP 200; `churn_rate=29.27%`, `F1=0.6520`, 12 cohort cells | **PASS** |
| **TC-03** | FR-03, FR-04 | `POST /api/predict` for high-risk Month-to-Month profile (2m tenure, 5 tickets, Manual Invoice) | HTTP 200; `risk_tier="High"` (>= 0.65 prob), >= 3 retention actions, `log_id >= 1` | HTTP 200; `risk_tier="High"`, actions & audit log returned | **PASS** |
| **TC-04** | FR-03 | `POST /api/predict` for loyal Two Year Premium profile (48m tenure, 0 tickets, 14.5 logins/wk) | HTTP 200; `risk_tier="Low"` (< 0.35 prob) | HTTP 200; `risk_tier="Low"` returned | **PASS** |
| **TC-05** | FR-05 | `POST /api/predict` with invalid input (`tenure_months=-5`, `monthly_charges_inr=0`) | HTTP 422 Unprocessable Entity validation error | HTTP 422 returned | **PASS** |
| **TC-06** | FR-01, FR-05 | `GET /api/customers` filtered pagination, `/api/customers/{id}`, `/api/predictions` | HTTP 200; 812 Month-to-Month accounts matched, single lookup & audit log OK | HTTP 200 across all 3 endpoints | **PASS** |
| **TC-07** | Activity 5 | `prepare_feature_matrix` leakage column exclusion check | `customer_id`, `exit_survey_sent`, and `churned` absent from model features | All 3 excluded cleanly | **PASS** |
| **TC-08** | FR-03 | `POST /api/predict-batch` (JSON) & `POST /api/predict-batch-csv` (CSV upload) | HTTP 200; vectorised scoring returns accurate High/Low risk tiers | HTTP 200; JSON (2 rows) & CSV (1 row) scored cleanly | **PASS** |
| **TC-09** | FR-04 | `POST /api/campaigns`, `PATCH /api/campaigns/{id}`, `GET /api/campaigns` | HTTP 201 create, HTTP 200 transition to `Retained`, HTTP 200 filtered list | All 3 campaign operations succeeded | **PASS** |
| **TC-10** | NFR-02 | `GET /api/ops-status` & `GET /` React MVI SPA verification | Secrets masked (`***MASKED***`), container flags true, React MVI SPA served | Verified masked secrets & React SPA | **PASS** |

---

## 4. Defects / Limitations Revealed During Testing & Resolution

1. **Missing Multipart Parser & Missing Numeric Fields:**
   - *Observation:* During CSV batch-upload testing (`POST /api/predict-batch-csv`), FastAPI raised a missing dependency error (`python-multipart` required for `UploadFile`); additionally dataset profiling showed 37 nulls in `total_charges_inr` and 22 in `avg_weekly_logins`.
   - *Resolution:* Added `python-multipart` to `requirements.txt` and environment, applied `SimpleImputer(strategy="median")` inside `ColumnTransformer` (`src/features.py`), fallback billing calculation in `POST /api/predict` / `predict_batch()`, and strict Pydantic input bounds (`tenure_months >= 0`, `monthly_charges_inr > 0`).
2. **Threshold & Precision/Recall Trade-Off Under Class Imbalance:**
   - *Observation:* With `29.27%` churn prevalence and `class_weight="balanced"`, `LogisticRegression` achieved strong Recall (`84.09%`, catching 74/88 churners with only 14 False Negatives) at Precision `53.24%` (65 False Positives).
   - *Documented Limitation:* Raising recall produces moderate false alarms (FP=65), acceptable for low-cost outreach offers, and dataset labels represent an anonymised synthetic snapshot rather than live CRM streams.
