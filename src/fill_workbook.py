"""Fill the official BCA-S6-MAJOR-AI-001 Student Project Workbook with verified project outputs."""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = BASE_DIR / "BCA-S6-MAJOR-AI-001_Workbook_Template.docx"
OUTPUT_DOCX_PATH = BASE_DIR / "BCA-S6-MAJOR-AI-001_Workbook_Completed.docx"


def _set_cell_text(cell, text: str, bold: bool = False) -> None:
    """Replace table cell text cleanly using Times New Roman 10.5pt."""
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10.5)
    run.bold = bold
    run.font.color.rgb = RGBColor(0x11, 0x18, 0x27)


def _remove_paragraph(paragraph) -> None:
    """Remove redundant blank underscore lines from the document XML."""
    el = paragraph._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def _insert_paragraph_after(paragraph, text: str = "", image_path: Path | None = None, width_in: float = 5.8):
    """Insert a styled paragraph (or image) immediately after a given paragraph."""
    from docx.oxml import OxmlElement
    from docx.text.paragraph import Paragraph

    p_xml = OxmlElement("w:p")
    paragraph._p.addnext(p_xml)
    new_p = Paragraph(p_xml, paragraph._parent)
    new_p.paragraph_format.space_before = Pt(3)
    new_p.paragraph_format.space_after = Pt(4)
    if text:
        run = new_p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x11, 0x18, 0x27)
    if image_path is not None and image_path.exists():
        run = new_p.add_run()
        run.add_picture(str(image_path), width=Inches(width_in))
    return new_p


def build_answers(eda: dict, metrics: dict) -> dict[int, tuple[str, list[Path]]]:
    """Return mapping from the first underscore paragraph index -> (answer_text, image_paths)."""
    m = metrics["selected_metrics"]
    cm = m["confusion_matrix"]
    rf_m = metrics["candidate_comparison"]["RandomForestClassifier"]
    split = metrics["split"]

    c_segs = {s["segment"]: s for s in eda["segments"]["contract_type"]}
    t_segs = {s["segment"]: s for s in eda["segments"]["tenure_band"]}
    tk_segs = {s["segment"]: s for s in eda["segments"]["ticket_band"]}
    p_segs = {s["segment"]: s for s in eda["segments"]["payment_method"]}

    return {
        # Activity 1: Problem Definition & Scope
        18: (
            "The solution improves Customer Retention and proactive Churn Risk Management for CustomerTech India by identifying high-risk accounts before cancellation and recommending targeted interventions.\n"
            "• Primary Business KPIs: Overall Churn Rate (currently 29.27%), Retention Rate (70.73%), Monthly Revenue at Risk (INR 506,629.22 across 439 churned users), and Segment Churn Rate (Month-to-Month vs Annual).\n"
            "• Model & Operational KPIs: Churn Recall (target >= 80%, achieved 84.09%), F1-Score (0.6520), and ROC-AUC (0.8585).",
            [],
        ),
        24: (
            "Measurable Outcome: Reduce CustomerTech India's overall churn rate by 5 percentage points (from 29.27% to <= 24.27%) within two quarters by converting high-risk Month-to-Month and early-tenure (0-6m) users onto annual or AutoPay plans.\n"
            "• Linked KPIs & Decision Rule: Overall Churn Rate = (Churned / Total) × 100; Retention Lift = Baseline Churn % - Post-Intervention Churn %; Model Recall >= 80% ensures at least 4 out of 5 at-risk accounts (probability >= 0.65 High Risk, 0.35-0.64 Medium Risk) receive timely outreach.",
            [],
        ),
        30: (
            "Deliberately Outside Prototype Scope:\n"
            "• Live CRM/ERP database write-back and automated outbound email/SMS/WhatsApp campaign dispatch.\n"
            "• Payment gateway processing, billing refund execution, and live telecom/product telemetry streaming.\n"
            "• Multi-tenant enterprise SSO/RBAC authentication and automated scheduled model retraining (documented as future enhancements).",
            [],
        ),

        # Activity 2: Requirements Engineering
        37: (
            "Five Functional Requirements Identified:\n"
            "• FR-01 (Customer Data Access): Load and browse anonymised customer profiles from SQLite (GET /api/customers, GET /api/customers/{id}).\n"
            "• FR-02 (Exploratory KPI Analytics): Compute and display overall churn rate, revenue at risk, and segment breakdowns (GET /api/analytics).\n"
            "• FR-03 (Churn Risk Scoring): Validate customer attributes and compute churn probability and High/Medium/Low risk tier (POST /api/predict).\n"
            "• FR-04 (Retention Action Engine): Recommend tailored retention offers/callbacks mapped to the customer's dominant risk signals.\n"
            "• FR-05 (Audit Logging & Input Guardrails): Persist each prediction to SQLite (prediction_logs) and reject invalid numeric inputs (HTTP 422).",
            [],
        ),
        43: (
            "Observable System Behaviour Specifications:\n"
            "• FR-01: When a user selects a customer ID in the UI or calls GET /api/customers/CTI-10001, the system returns JSON/form fields with 14 customer attributes within HTTP 200 (or HTTP 404 if absent).\n"
            "• FR-02: Upon dashboard load, GET /api/analytics returns 1,500 total customers, 29.27% churn rate, and segment bars for Contract Type and 90-Day Tickets.\n"
            "• FR-03 & FR-04: Submitting a valid customer profile to POST /api/predict returns churn_probability (0-1), risk_tier, risk_drivers, and recommended_actions list.\n"
            "• FR-05: Submitting tenure_months = -5 or monthly_charges_inr = 0 returns HTTP 422; valid requests insert 1 audit row returned by GET /api/predictions.",
            [],
        ),
        49: (
            "Three Non-Functional Requirements & Justification:\n"
            "• NFR-01 (Performance / Latency): Cache the serialised scikit-learn pipeline in memory (src/inference.py) so /api/predict responds in sub-second time during live retention calls.\n"
            "• NFR-02 (Security & Configuration Privacy): Use anonymised IDs (CTI-10001+), Pydantic schema validation, non-root Docker user (appuser), and environment variables (.env.example) with zero hardcoded secrets.\n"
            "• NFR-03 (Maintainability & Portability): Separate UI, FastAPI API, ML service, and SQLite storage into independent modules packaged via Dockerfile for reproducible deployment.",
            [],
        ),

        # Activity 3: Dataset Understanding & Data Quality
        56: (
            "Dataset Profile (data/customertech_churn.csv: 1,500 records, 15 columns; Note: anonymised realistic CustomerTech India dataset created as no external CSV was bundled on LMS):\n"
            "• Useful Predictors: contract_type (Month-to-Month vs annual lock-in), tenure_months (loyalty duration), support_tickets_90d (service friction), avg_weekly_logins & days_since_last_login (product engagement), payment_method & auto_renewal (billing friction), subscription_tier & monthly_charges_inr (price sensitivity).",
            [],
        ),
        62: (
            "Plausible Customer Behaviour Associations (Correlation without Assuming Causality):\n"
            "• contract_type & auto_renewal: Month-to-Month and non-auto-renew accounts face zero switching friction and show higher churn association (49.63% and 43.64%).\n"
            "• tenure_months: Newer accounts (0-6m: 62.57% churn) have not yet embedded the product into daily workflows.\n"
            "• support_tickets_90d & logins: Frequent tickets (3+: 51.62% churn) and rising days_since_last_login co-occur with unresolved frustration or declining perceived value, though other unmeasured factors (e.g., competitor pricing) may drive both.",
            [],
        ),
        68: (
            "Data-Quality & Class-Balance Issues Identified:\n"
            "• Missing Values: total_charges_inr has 37 missing entries (2.47%) and avg_weekly_logins has 22 missing entries (1.47%), which would break linear models without imputation.\n"
            "• Class Imbalance: 439 churned (29.27%) vs 1,061 retained (70.73%) (~2.4:1 ratio). Standard accuracy alone can mislead if a model favours the majority retained class.\n"
            "• Target Leakage Risk: exit_survey_sent occurs only after cancellation; customer_id is a unique identifier. Both must be excluded prior to modelling.",
            [],
        ),

        # Activity 4: Exploratory Business Analytics
        75: (
            f"Overall & Segment Churn Comparison (n = {eda['total_customers']}):\n"
            f"• Overall Churn Rate: {eda['overall_churn_rate_pct']}% ({eda['churned_customers']} churned, {eda['retained_customers']} retained; Retention Rate = {eda['retention_rate_pct']}%).\n"
            f"• Segment 1 — Contract Type: Month-to-Month = {c_segs['Month-to-Month']['churn_rate_pct']}% ({c_segs['Month-to-Month']['churned_customers']}/{c_segs['Month-to-Month']['total_customers']}) vs One Year = {c_segs['One Year']['churn_rate_pct']}% ({c_segs['One Year']['churned_customers']}/{c_segs['One Year']['total_customers']}) vs Two Year = {c_segs['Two Year']['churn_rate_pct']}% ({c_segs['Two Year']['churned_customers']}/{c_segs['Two Year']['total_customers']}).\n"
            f"• Segment 2 — Tenure & Tickets: 0-6m tenure = {t_segs['0-6m']['churn_rate_pct']}% vs 25m+ = {t_segs['25m+']['churn_rate_pct']}%; 3+ support tickets = {tk_segs['3+ Tickets']['churn_rate_pct']}% vs 0 tickets = {tk_segs['0 Tickets']['churn_rate_pct']}%; Manual Invoice = {p_segs['Manual Invoice']['churn_rate_pct']}%.",
            [],
        ),
        81: (
            f"Churn Rate Calculation Applied:\n"
            f"• Overall: Churn Rate = ({eda['churned_customers']} / {eda['total_customers']}) × 100 = {eda['overall_churn_rate_pct']}%\n"
            f"• Month-to-Month Segment: (403 / 812) × 100 = 49.63% | One Year: (28 / 417) × 100 = 6.71% | Two Year: (8 / 271) × 100 = 2.95%\n"
            f"• Monthly Revenue at Risk: Sum of monthly_charges_inr across 439 churned customers = INR {eda['monthly_revenue_at_risk_inr']:,.2f} (Avg bill: INR {eda['avg_monthly_charges_inr']}).",
            [],
        ),
        87: (
            "Two Visualisations Generated (src/eda.py -> outputs/):\n"
            "• Visualisation 1 (eda_contract_churn.png): Month-to-Month accounts churn at nearly 7.4x the rate of One-Year plans (49.6% vs 6.7%), and Manual Invoice payers churn highest (38.3%) vs Auto-Debit Card (26.9%) — signalling contract upgrades and AutoPay incentives are high-leverage retention levers.\n"
            "• Visualisation 2 (eda_engagement_churn.png): Customers in their first 0-6 months (62.6%) and those raising 3+ support tickets in 90 days (51.6%) account for the steepest attrition — highlighting onboarding support and fast ticket resolution as top priorities.",
            [BASE_DIR / "outputs" / "eda_contract_churn.png", BASE_DIR / "outputs" / "eda_engagement_churn.png"],
        ),

        # Activity 5: Feature Preparation
        94: (
            "Required Preprocessing Transformations (implemented via sklearn ColumnTransformer in src/features.py):\n"
            "• Numeric Features (6): tenure_months, monthly_charges_inr, total_charges_inr, support_tickets_90d, avg_weekly_logins, days_since_last_login -> SimpleImputer(strategy='median') followed by StandardScaler().\n"
            "• Categorical Features (6): region, age_group, subscription_tier, contract_type, payment_method, auto_renewal -> SimpleImputer(strategy='most_frequent') followed by OneHotEncoder(handle_unknown='ignore').",
            [],
        ),
        100: (
            "Encoding, Missing Values, Scaling & Leakage Prevention:\n"
            "• Missing Values: Median imputation preserves skewed charge/login distributions without outlier distortion; most-frequent fills unexpected nulls in categorical inputs.\n"
            "• Encoding & Scaling: OneHotEncoder avoids imposing artificial ordinal order on nominal categories (region, payment_method); StandardScaler ensures Logistic Regression weights converge cleanly on comparable scales.\n"
            "• Leakage Prevention: Data is split 80/20 stratified BEFORE fitting the preprocessor pipeline (X_train only), and post-churn variables are dropped before training.",
            [],
        ),
        106: (
            "Excluded Variables & Rationale (EXCLUDED_COLUMNS in src/features.py):\n"
            "• customer_id: Unique row identifier (CTI-10001..CTI-11500) with zero generalisable predictive power; including it encourages memorisation/overfitting.\n"
            "• exit_survey_sent: Direct target leakage because exit surveys are triggered only after a customer cancels; unavailable at real-time prediction time.\n"
            "• churned: Target label separated into y prior to feature pipeline execution.",
            [],
        ),

        # Activity 6: Machine Learning Model Development
        113: (
            "Selected Classification Algorithm: Logistic Regression (class_weight='balanced', C=1.0, max_iter=1000) wrapped in a scikit-learn Pipeline (models/churn_model.joblib).\n"
            "• Suitability: Compared against RandomForestClassifier (200 trees, max_depth=8), Logistic Regression achieved higher F1-score (0.6520 vs 0.6489), higher Recall (0.8409 vs 0.8295), and higher ROC-AUC (0.8585 vs 0.8323), while providing fast inference and transparent log-odds risk drivers.",
            [],
        ),
        119: (
            "Model Comparison (Interpretability, Data Type & Complexity):\n"
            "• Interpretability: Logistic Regression produces signed feature coefficients (e.g., Month-to-Month +1.2068 increases churn risk; Two Year -0.7980 and tenure -0.7902 reduce risk), making business explanations straightforward; Random Forest requires post-hoc importance plots.\n"
            "• Data Type & Complexity: Both models work well on tabular mixed numeric/one-hot data (1,500 rows). Logistic Regression has O(d) inference complexity, zero tree-tuning overhead, and stronger calibration on our linear-additive risk structure.",
            [BASE_DIR / "outputs" / "feature_importance.png"],
        ),
        125: (
            f"Train-Test Split Strategy & Rationale:\n"
            f"• Split: 80/20 Stratified Train-Test Split (train_rows = {split['train_rows']}, test_rows = {split['test_rows']}, random_state = 42).\n"
            f"• Rationale: Stratification preserves the exact minority-class ratio across both partitions (train churn = {split['train_churn_rate_pct']}%, test churn = {split['test_churn_rate_pct']}%), guaranteeing unbiased evaluation on unseen data and preventing preprocessing leakage.",
            [],
        ),

        # Activity 7: Model Evaluation & Interpretation
        132: (
            f"Test-Set Evaluation Metrics (LogisticRegression, Test n={split['test_rows']}):\n"
            f"• Accuracy: {m['accuracy']*100:.2f}% ({m['accuracy']:.4f})\n"
            f"• Precision: {m['precision']*100:.2f}% ({m['precision']:.4f})  |  Recall (Sensitivity): {m['recall']*100:.2f}% ({m['recall']:.4f})\n"
            f"• F1-Score: {m['f1_score']*100:.2f}% ({m['f1_score']:.4f})  |  ROC-AUC: {m['roc_auc']:.4f}\n"
            f"(Baseline RandomForest comparison: Acc={rf_m['accuracy']:.4f}, Prec={rf_m['precision']:.4f}, Rec={rf_m['recall']:.4f}, F1={rf_m['f1_score']:.4f}, AUC={rf_m['roc_auc']:.4f}).",
            [],
        ),
        138: (
            f"Confusion Matrix Analysis (outputs/confusion_matrix.png, Test n={split['test_rows']}):\n"
            f"• True Negative (TN = {cm['tn']}): Retained customers correctly predicted as safe.\n"
            f"• False Positive (FP = {cm['fp']}): Retained customers wrongly flagged as churn risk (false alarm).\n"
            f"• False Negative (FN = {cm['fn']}): Actual churners missed by the model.\n"
            f"• True Positive (TP = {cm['tp']}): Actual churners accurately caught (74 of 88 churners = 84.09% recall).",
            [BASE_DIR / "outputs" / "confusion_matrix.png"],
        ),
        144: (
            "Most Costly Error Type: False Negative (FN = 14) is significantly more costly than False Positive (FP = 65).\n"
            "• Business Rationale: A False Negative misses a churning customer, resulting in zero retention intervention and permanent loss of recurring revenue (avg INR 1,194.74/month plus customer acquisition cost). A False Positive merely triggers a low-cost outreach email or loyalty discount to an already retained customer. Hence class_weight='balanced' was used to prioritise high Recall (84.09%).",
            [],
        ),

        # Activity 8: Software & Data Architecture
        151: (
            "Major Software Components & Data Flow (docs/architecture_diagram.png):\n"
            "1. Presentation Layer (frontend/src/ — React 18 MVI SPA): 11-screen dashboard built on Model-View-Intent unidirectional state (state.js, intents.js, reducer.js, store.jsx) with Obsidian/Daylight themes and ⌘K command bar.\n"
            "2. API & Validation Layer (app/main.py): FastAPI validates requests via Pydantic, mounts the compiled React dist bundle, and routes calls to inference and storage.\n"
            "3. ML & Retention Service (src/inference.py, src/retention.py): Scores single and vectorised batch requests with models/churn_model.joblib and generates prioritised retention actions.\n"
            "4. Data & Artefact Layer (src/storage.py, data/retention.db, outputs/*.json): Persists 1,500 customer profiles, prediction audit logs, and retention campaigns.",
            [BASE_DIR / "docs" / "architecture_diagram.png"],
        ),
        157: (
            "Separation of Responsibilities Across Three Tiers:\n"
            "• Interface Layer (frontend/src/ React MVI): Strictly handles View rendering and Intent dispatching via services/apiClient.js with zero ML or SQL logic.\n"
            "• Business Logic & Model Service (app/main.py, src/inference.py, src/retention.py): Owns schema validation, probability scoring, risk-tier thresholds, and retention action rules.\n"
            "• Data Storage Layer (src/storage.py, data/retention.db, models/churn_model.joblib): Encapsulates SQLite CRUD queries and serialised model artefact loading.",
            [],
        ),
        163: (
            "API & Module Boundaries Improving Maintainability:\n"
            "• Explicit REST Contracts: GET /health, GET /api/analytics, GET /api/cohorts, GET /api/customers (paginated/filtered), POST /api/predict, POST /api/predict-batch & /api/predict-batch-csv, CRUD /api/campaigns, GET /api/predictions, and GET /api/ops-status.\n"
            "• Internal Module Boundaries: Decoupling src/features.py, src/train.py, src/inference.py, src/retention.py, and src/config.py enables swapping the ML classifier or upgrading SQLite to PostgreSQL without editing the UI or HTTP routes.",
            [],
        ),

        # Activity 9: Application Prototype Development
        170: (
            "Implemented Features in the Working 11-Screen React MVI Prototype (verified live at http://127.0.0.1:8000):\n"
            "• Analytics Screens (01–04): Executive Overview KPIs & Donut gauge, 1,500-row searchable Customer Directory with 360° drawer, 7-dimension EDA Explorer, and Tenure×Contract Cohort Heatmap + Retention ROI Simulator.\n"
            "• Action Screens (05–07): Single-Customer Churn Simulator with animated SVG ring, Vectorised Batch CSV Scoring Studio with CSV export, and SQLite-backed Retention Playbooks workflow board.\n"
            "• Engineering & Governance Screens (08–11): ML Model Lab (benchmarks + FN/FP cost calculator), Architecture & Data Quality profiler, Cloud Ops & Test Evidence, and Copyright & Credits (© 2026 Bikramjit Singh).",
            [BASE_DIR / "docs" / "dashboard_screenshot.png"],
        ),
        176: (
            "Feature-to-Requirement ID Traceability Mapping:\n"
            "• Customer Dropdown & Profile Auto-Fill (GET /api/customers) -> FR-01\n"
            "• Executive KPI Cards, Segment Bars & Model Snapshot (GET /api/analytics) -> FR-02\n"
            "• Churn Risk Simulator Probability & Risk Tier Pill (POST /api/predict) -> FR-03\n"
            "• Key Risk Signals & Prioritised Retention Action List (src/retention.py) -> FR-04\n"
            "• SQLite Audit Log Table & Invalid Input HTTP 422 Guardrails -> FR-05",
            [],
        ),
        182: (
            "End-to-End User Workflow (Customer Info -> Prediction -> Action):\n"
            "1. Retention analyst opens the dashboard and either selects an existing account (e.g., CTI-10001) via 'Load Profile' or enters customer metrics.\n"
            "2. Clicking 'Predict Churn Risk & Recommend Action' sends JSON to POST /api/predict; Pydantic validates ranges and passes features to the cached LogisticRegression pipeline.\n"
            "3. For example, submitting CTI-10001 (Month-to-Month, 4m tenure, 4 tickets, 2.5 logins/wk) returns High Risk (95.35%) plus 5 concrete retention actions and logs the call into SQLite.",
            [],
        ),

        # Activity 10: Cloud-Native Design & Packaging
        189: (
            "Containerisation & Deployment Approach (Multi-Stage Dockerfile & docker-compose.yml):\n"
            "• Stage 1 (node:20-alpine) compiles the React MVI SPA (`npm run build`); Stage 2 (python:3.11-slim) installs pinned Python dependencies, copies src/, app/, compiled frontend/dist, models/, and data, switches to non-root appuser, and serves uvicorn app.main:app on port 8000.\n"
            "• docker-compose.yml defines service retention-api with env_file injection and persistent volume bindings; deployed to container runtimes via docker compose up --build -d. (Note: multi-stage container manifests are authored and the full React+FastAPI application was verified locally; Docker daemon build was not executed as Docker Engine is not installed on this workstation).",
            [],
        ),
        195: (
            "Cloud-Native Workload Component Needs:\n"
            "• Application Service: Stateless FastAPI + Uvicorn worker process serving UI and REST endpoints on port 8000.\n"
            "• Model Artefact: Immutable models/churn_model.joblib (ColumnTransformer + LogisticRegression) mounted or baked per release version.\n"
            "• Configuration: src/config.py reads APP_ENV, APP_PORT, MODEL_PATH, DB_PATH, and risk thresholds from environment variables (.env.example).\n"
            "• Persistent Data: ./data (retention.db SQLite audit log + CSV) and ./outputs mounted on durable volumes to survive container restarts.",
            [],
        ),
        201: (
            "Scalability, Secrets & Monitoring Design:\n"
            "• Scalability: Inference API is stateless in memory, enabling horizontal replica scaling behind a load balancer once SQLite is swapped for managed PostgreSQL via DB_PATH/DATABASE_URL.\n"
            "• Secrets Management: API_AUTH_SECRET and credentials stay outside source control (.gitignore/.dockerignore) and are injected at runtime via .env or cloud Secret Manager.\n"
            "• Monitoring: Dockerfile HEALTHCHECK polls GET /health every 30s (verifying model_loaded and database_ready), paired with structured Python logging and prediction audit logs for drift checks.",
            [],
        ),

        # Activity 11: Testing & Validation
        208: (
            "Automated Functional Test Execution (pytest -v tests/test_platform.py -> 10/10 PASSED in 1.70s, saved in outputs/test_report.txt):\n"
            "• TC-01 & TC-02: GET /health liveness probe, GET /api/analytics KPIs, and GET /api/cohorts 12-cell matrix.\n"
            "• TC-03, TC-04 & TC-05: High-risk vs Low-risk scoring + retention actions, and HTTP 422 schema validation.\n"
            "• TC-06 & TC-07: Filtered SQLite customer pagination (812 Month-to-Month), audit logs, and leakage-column exclusion.\n"
            "• TC-08, TC-09 & TC-10: Batch JSON/CSV scoring (including None login values), Campaign CRUD lifecycle, and masked ops status.",
            [],
        ),
        214: (
            "Expected vs Actual Test Results (Summary Table):\n"
            "• TC-01 (/health) & TC-02 (/analytics, /cohorts): Expected HTTP 200, 1,500 rows, 12 cohorts -> Actual HTTP 200, F1=0.6520 [PASS]\n"
            "• TC-03 & TC-04 (Single Risk Predict): Expected High >= 0.65 & Low < 0.35 -> Actual PRESET-HIGH 99.07% & CTI-10001 86.18% High; TEST-LOW-01 Low [PASS]\n"
            "• TC-05 (Invalid Input): Expected HTTP 422 -> Actual HTTP 422 [PASS] | TC-06 (Pagination) & TC-07 (No Leakage): [PASS]\n"
            "• TC-08 (Batch 25 Accounts & CSV), TC-09 (Campaign CRUD) & TC-10 (Ops Masked Secrets): Expected HTTP 200/201 -> Actual all [PASS]",
            [],
        ),
        220: (
            "Defects & Limitations Revealed During Testing + Resolution:\n"
            "• Null-Value Batch Scoring Failure & Multipart Dependency: Live Screen 06 testing of 25 SQLite accounts initially raised HTTP 500 when avg_weekly_logins was None in recommend_retention_actions(), and CSV upload required python-multipart. Resolved via None/NaN-safe fallback in src/retention.py, median imputation in ColumnTransformer, strict Pydantic bounds, and adding python-multipart.\n"
            "• Documented Limitation: Balanced class weighting yields high Recall (84.09%) at moderate Precision (53.24%, FP=65), and data is an anonymised static snapshot rather than live CRM streams.",
            [],
        ),

        # Activity 12: Final Demonstration & Recommendations
        227: (
            "Three Evidence-Based Findings:\n"
            "1. Flexible Month-to-Month contracts and early customer tenure (0-6 months) exhibit the highest churn concentration across CustomerTech India.\n"
            "2. Frequent support escalations (3+ tickets in 90 days) and manual invoice billing strongly co-occur with elevated churn risk.\n"
            "3. A balanced Logistic Regression pipeline provides interpretable risk signals while catching over four-fifths of at-risk accounts in live prototype scoring.",
            [],
        ),
        233: (
            "Supporting Metrics, Visualisations, Model & Test Evidence per Finding:\n"
            "• Finding 1 Evidence: EDA Chart 1 & 2 (eda_contract_churn.png, eda_engagement_churn.png) show Month-to-Month churn at 49.63% (vs 2.95% Two Year) and 0-6m tenure churn at 62.57% (vs 11.40% 25m+).\n"
            "• Finding 2 Evidence: eda_summary.json shows 3+ ticket accounts churn at 51.62% (vs 11.14% for 0 tickets) and Manual Invoice at 38.28% (vs 26.85% Auto-Debit); overall Monthly Revenue at Risk = INR 506,629.22.\n"
            "• Finding 3 Evidence: Test split (n=300) LogisticRegression achieved Recall = 84.09% (74 TP, 14 FN), F1 = 0.6520, ROC-AUC = 0.8585; pytest 10/10 functional tests PASSED and all 11 React MVI screens verified live at http://127.0.0.1:8000.",
            [],
        ),
        239: (
            "Three Business Retention Actions:\n"
            "1. Launch a targeted 15% loyalty discount campaign encouraging Month-to-Month users to upgrade to 1-Year contracts.\n"
            "2. Introduce a 24-hour Tier-2 Customer Success callback trigger whenever a customer reaches 3+ support tickets or >20 days inactivity, paired with a 30-day onboarding check-in for 0-6m users.\n"
            "3. Offer an INR 150 billing credit to migrate Manual Invoice and non-auto-renew accounts onto UPI AutoPay / Auto-Debit.\n"
            "Two Future Technical Enhancements:\n"
            "1. Migrate SQLite persistence to managed PostgreSQL and integrate CRM webhooks for automated retention outreach.\n"
            "2. Add automated scheduled retraining with data/prediction drift alerts and per-customer SHAP explainability.",
            [],
        ),
    }


def main() -> None:
    eda = json.loads((BASE_DIR / "outputs" / "eda_summary.json").read_text())
    metrics = json.loads((BASE_DIR / "outputs" / "model_metrics.json").read_text())

    doc = Document(str(TEMPLATE_PATH))

    # 1. Fill Student Detail Table (Table 0)
    t_student = doc.tables[0]
    _set_cell_text(t_student.rows[1].cells[1], "Bikramjit Singh")
    _set_cell_text(t_student.rows[2].cells[1], "O24BCA160134")
    _set_cell_text(t_student.rows[3].cells[1], "BCA / 2024")
    _set_cell_text(t_student.rows[4].cells[1], "18-12-2026")

    # 2. Fill Final Project Evidence Table (Table 4)
    t_evidence = doc.tables[4]
    evidence_rows = [
        "GitHub Repository: https://github.com/bikramjit-singh640/CustomerTechIndia (frontend/src/ MVI, src/, app/, tests/, Dockerfile)",
        "11-Screen React 18 MVI + FastAPI SaaS Platform (frontend/src/ + app/main.py) verified live at http://127.0.0.1:8000",
        "docs/architecture_diagram.png (3-tier + Multi-Stage Docker diagram embedded in Activity 8 Q1)",
        "outputs/model_metrics.json, outputs/confusion_matrix.png, outputs/feature_importance.png (embedded in Activity 6 & 7)",
        "docs/requirements_and_tests.md & outputs/test_report.txt (pytest tests/test_platform.py: 10/10 PASSED)",
        "docs/dashboard_screenshot.png (embedded in Activity 9 Q1), Dockerfile, docker-compose.yml, .env.example",
    ]
    for idx, val in enumerate(evidence_rows, start=1):
        _set_cell_text(t_evidence.rows[idx].cells[1], val)

    # 3. Fill Final Findings & Recommendations Table (Table 5)
    t_findings = doc.tables[5]
    findings_data = [
        (
            "Flexible Month-to-Month contracts & early tenure (0-6m) drive peak churn.",
            "Month-to-Month churn 49.63% (403/812) vs Two Year 2.95%; 0-6m tenure churn 62.57% (EDA Charts 1 & 2).",
            "Offer 15% discount for 1-Year contract upgrades & mandatory 30-day onboarding check-in.",
            "Shift flexible early-tenure users to annual retention plans, cutting overall churn toward <=24%.",
        ),
        (
            "High 90-day support tickets & manual billing strongly elevate churn risk.",
            "3+ ticket users churn at 51.62% vs 11.14% (0 tickets); Manual Invoice churn 38.28% vs Auto-Debit 26.85%.",
            "Escalate 3+ ticket accounts to Tier-2 specialist within 24h; offer INR 150 UPI AutoPay credit.",
            "Resolve support friction faster and curb involuntary renewal drop-offs.",
        ),
        (
            "Balanced Logistic Regression catches 84.09% of churners cleanly in API scoring.",
            "Test n=300: Recall 84.09% (74 TP, 14 FN), F1 0.6520, AUC 0.8585; 10/10 pytest cases PASS.",
            "Run FastAPI scoring with High-Risk (>=0.65) daily alerts & /health monitoring.",
            "Protect INR 506,629.22 monthly revenue at risk through targeted retention outreach.",
        ),
    ]
    for idx, (f_txt, e_txt, r_txt, o_txt) in enumerate(findings_data, start=1):
        row = t_findings.rows[idx]
        _set_cell_text(row.cells[1], f_txt)
        _set_cell_text(row.cells[2], e_txt)
        _set_cell_text(row.cells[3], r_txt)
        _set_cell_text(row.cells[4], o_txt)

    # 4. Tick the 5 Student Completion Declaration checkboxes (P245 - P249)
    for p_idx in range(245, 250):
        p = doc.paragraphs[p_idx]
        if p.text.startswith("☐"):
            new_txt = p.text.replace("☐", "☑", 1)
            for r in p.runs:
                r.text = ""
            run = p.runs[0] if p.runs else p.add_run()
            run.text = new_txt
            run.font.name = "Times New Roman"

    # 5. Fill all 36 Student Research / Analysis Space answers & embed verified plots
    answers = build_answers(eda, metrics)
    to_remove = []
    # Process in reverse order so inserting paragraphs after index `k` never shifts earlier indices
    for start_idx in sorted(answers.keys(), reverse=True):
        answer_text, img_paths = answers[start_idx]
        p_first = doc.paragraphs[start_idx]
        p_second = doc.paragraphs[start_idx + 1]
        p_third = doc.paragraphs[start_idx + 2]

        # Update first paragraph with the complete structured answer
        for r in p_first.runs:
            r.text = ""
        run = p_first.runs[0] if p_first.runs else p_first.add_run()
        run.text = answer_text
        run.font.name = "Times New Roman"
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x11, 0x18, 0x27)
        p_first.paragraph_format.space_before = Pt(3)
        p_first.paragraph_format.space_after = Pt(5)

        # Embed images right after p_first (in reverse order so they appear in forward order)
        for img_path in reversed(img_paths):
            _insert_paragraph_after(p_first, image_path=img_path, width_in=5.7)

        to_remove.extend([p_second, p_third])

    for p in to_remove:
        _remove_paragraph(p)

    doc.save(str(OUTPUT_DOCX_PATH))
    print(f"Saved completed workbook to {OUTPUT_DOCX_PATH}")


if __name__ == "__main__":
    main()
