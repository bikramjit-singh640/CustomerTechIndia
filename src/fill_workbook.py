"""Fill the official BCA-S6-MAJOR-AI-001 Student Project Workbook with verified project outputs."""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = BASE_DIR / "BCA-S6-MAJOR-AI-001_Workbook_Template.docx"
OUTPUT_DOCX_PATH = BASE_DIR / "BCA-S6-MAJOR-AI-001_Workbook_Completed.docx"


def build_evidence_items() -> list[str]:
    """Return shared evidence descriptions for Table 4 in DOCX and PDF exports."""
    return [
        "GitHub Repository: https://github.com/bikramjit-singh640/CustomerTechIndia (React 18 MVI, FastAPI, ML, Dockerfile, render.yaml)",
        "Live Deployed App: https://customertech-india.onrender.com (11-Screen React 18 MVI + FastAPI Platform)",
        "docs/architecture_diagram.png & docs/Data_Dictionary.xlsx (15-column schema; embedded in Activity 8 Q1)",
        "outputs/model_metrics.json, confusion_matrix.png, feature_importance.png (embedded in Activity 6 & 7)",
        "docs/BCA-S6-MAJOR-AI-001_Evidence_Tracker.xlsx, docs/requirements_and_tests.md & outputs/test_report.txt (pytest: 10/10 PASSED)",
        "docs/dashboard_screenshot.png (embedded in Activity 9 Q1), Dockerfile, docker-compose.yml, render.yaml",
    ]


def build_final_findings(eda: dict, metrics: dict) -> list[tuple[str, str, str, str]]:
    """Return shared Table 5 Final Findings rows from exact verified EDA and model outputs."""
    c_segs = {s["segment"]: s for s in eda["segments"]["customer_segment"]}
    sat_segs = {s["segment"]: s for s in eda["segments"]["satisfaction_band"]}
    t_segs = {s["segment"]: s for s in eda["segments"]["tenure_band"]}
    tk_segs = {s["segment"]: s for s in eda["segments"]["ticket_band"]}
    pf_segs = {s["segment"]: s for s in eda["segments"]["payment_failure_band"]}
    m = metrics["selected_metrics"]
    cm = m["confusion_matrix"]

    return [
        (
            "Retail segment accounts & low satisfaction (1-2) drive highest churn exposure.",
            f"Retail churn {c_segs['Retail']['churn_rate_pct']}% ({c_segs['Retail']['churned_customers']}/{c_segs['Retail']['total_customers']}) vs Enterprise {c_segs['Enterprise']['churn_rate_pct']}%; Low Satisfaction (1-2) {sat_segs['1-2 (Low)']['churn_rate_pct']}%.",
            "Trigger 30-day onboarding outreach for 0-6m Retail accounts & priority CSAT recovery after ratings <= 2.",
            f"Reduce early-tenure (0-6m: {t_segs['0-6m']['churn_rate_pct']}%) & Retail attrition while lifting repeat 90D orders.",
        ),
        (
            "Frequent support tickets (3+), slow SLA response & payment failures elevate churn.",
            f"3+ ticket accounts churn at {tk_segs['3+ Tickets']['churn_rate_pct']}% vs {tk_segs['0 Tickets']['churn_rate_pct']}% (0 tickets); 2+ payment failures churn at {pf_segs['2+ Failures']['churn_rate_pct']}%.",
            "Enforce <= 8h Tier-2 support SLA on 3+ tickets & send UPI AutoPay retry credit on failed payments.",
            "Resolve support friction faster and prevent involuntary renewal drop-offs across SMB & Retail cohorts.",
        ),
        (
            f"RandomForestClassifier catches {m['recall'] * 100:.2f}% of churners cleanly in API & batch scoring.",
            f"Test n=300: Acc {m['accuracy'] * 100:.2f}%, Prec {m['precision'] * 100:.2f}%, Rec {m['recall'] * 100:.2f}% ({cm['tp']} TP, {cm['fn']} FN), F1 {m['f1_score']:.4f}, AUC {m['roc_auc']:.4f}; 10/10 pytest PASS.",
            "Run decision-support scoring with High-Risk (>= 0.65) daily playbooks & /health monitoring.",
            f"Protect INR {eda['monthly_revenue_at_risk_inr']:,.2f} monthly revenue at risk via targeted retention playbooks.",
        ),
    ]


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
    lr_m = metrics["candidate_comparison"]["LogisticRegression"]
    split = metrics["split"]
    top_drivers = metrics["top_drivers"]

    c_segs = {s["segment"]: s for s in eda["segments"]["customer_segment"]}
    sat_segs = {s["segment"]: s for s in eda["segments"]["satisfaction_band"]}
    t_segs = {s["segment"]: s for s in eda["segments"]["tenure_band"]}
    tk_segs = {s["segment"]: s for s in eda["segments"]["ticket_band"]}
    pf_segs = {s["segment"]: s for s in eda["segments"]["payment_failure_band"]}
    reg_segs = {s["segment"]: s for s in eda["segments"]["region"]}

    return {
        # Activity 1: Problem Definition & Scope
        18: (
            f"The solution improves Customer Retention and proactive Churn Risk Management for CustomerTech India by forecasting account churn probability across 1,500 accounts and triggering targeted retention interventions.\n"
            f"• Primary Business KPIs: Overall Churn Rate ({eda['overall_churn_rate_pct']}% across {eda['churned_customers']}/{eda['total_customers']} accounts), Retention Rate ({eda['retention_rate_pct']}%), Avg Monthly Spend (INR {eda['avg_monthly_spend_inr']:,.2f}), and Monthly Revenue at Risk (INR {eda['monthly_revenue_at_risk_inr']:,.2f}).\n"
            f"• Model & Decision-Support KPIs: Recall ({m['recall'] * 100:.2f}%), Precision ({m['precision'] * 100:.2f}%), F1-Score ({m['f1_score']:.4f}), and ROC-AUC ({m['roc_auc']:.4f}), treating predictions strictly as decision support.",
            [],
        ),
        24: (
            f"Measurable Outcome: Reduce CustomerTech India's overall churn rate by 8 percentage points (from {eda['overall_churn_rate_pct']}% toward <= 50.0%) within two quarters by intervening on high-risk Retail (currently {c_segs['Retail']['churn_rate_pct']}%) and early-tenure 0-6m ({t_segs['0-6m']['churn_rate_pct']}%) accounts.\n"
            f"• Linked KPI Formula & Rule: Churn Rate = (Churned / Total) x 100; Recall >= 80% guarantees catching at least 4 in 5 churning customers (High Risk >= 0.65, Medium Risk 0.35-0.64) so retention pods protect monthly revenue at risk (INR {eda['monthly_revenue_at_risk_inr']:,.2f}).",
            [],
        ),
        30: (
            "Deliberately Outside Academic Prototype Scope:\n"
            "• Direct CRM write-back and automated outbound WhatsApp/SMS/email billing triggers.\n"
            "• Live payment gateway settlement, refund execution, and real-time clickstream ingestion.\n"
            "• Multi-tenant enterprise SSO/RBAC and automated production model retraining pipelines (logged as future enhancements).",
            [],
        ),

        # Activity 2: Requirements Engineering
        37: (
            "Functional Requirements (aligned with official Requirements Tracker FR-01..FR-03 + workflow extensions):\n"
            "• FR-01 (Core Customer KPI Dashboard): Display Total Customers (1,500), Churn Rate (58.0%), Monthly Revenue at Risk (INR 1,352,093.18), segment charts, and searchable SQLite customer directory (GET /api/analytics, GET /api/cohorts, GET /api/customers).\n"
            "• FR-02 (Customer Attribute Ingestion): Accept all 14 Data Dictionary feature attributes via Simulator UI (POST /api/predict) or Batch CSV Upload (POST /api/predict-batch-csv) with strict Pydantic validation (HTTP 422 on invalid inputs).\n"
            "• FR-03 (Churn-Risk & Action Output): Return churn probability (0-100%), predicted Churned label (Yes/No), risk tier (High/Medium/Low), top drivers, and tailored retention playbooks logged to SQLite.",
            [],
        ),
        43: (
            "Observable System Behaviour Specifications:\n"
            "• FR-01: Opening Overview or calling GET /api/analytics returns 1,500 accounts, 58.0% churn, Customer_Segment & Satisfaction_Score breakdowns, and Cohort Matrix; GET /api/customers/{Customer_ID} returns 15 Data Dictionary fields (or HTTP 404).\n"
            "• FR-02: Submitting Tenure_Months = -5 or Monthly_Spend_INR = 0 triggers HTTP 422; valid JSON/CSV batches tolerate missing optional values (Satisfaction_Score, Avg_Response_Hours, Discount_Usage_Pct) via median imputation.\n"
            "• FR-03: Submitting valid features to POST /api/predict returns churn_probability, predicted_churn (Yes/No), risk_tier, recommended_actions, and inserts an audit log row returned by GET /api/predictions.",
            [],
        ),
        49: (
            "Non-Functional Requirements & Justification (aligned with NFR-01, NFR-02 + modularity):\n"
            "• NFR-01 (Reliability & Demo Responsiveness): Cache the trained sklearn pipeline in memory on FastAPI startup and use indexed SQLite queries + vectorised DataFrame batch scoring so endpoints respond smoothly with /health readiness returning HTTP 200 OK.\n"
            "• NFR-02 (Privacy & Zero PII Exposure): Store only anonymised Customer_ID (CTI-10001..CTI-11500) and banded Age_Group with zero names, emails, phones, or street addresses; mask API_AUTH_SECRET as ***MASKED*** in /api/ops-status and run Docker as non-root appuser.\n"
            "• NFR-03 (Maintainability & Cloud Portability): Separate React 18 MVI UI, FastAPI routes, ML inference, and SQLite persistence cleanly for local/Docker/Render portability.",
            [],
        ),

        # Activity 3: Dataset Understanding & Data Quality
        56: (
            "Official Data Dictionary Profile (docs/Data_Dictionary.xlsx -> data/customertech_churn.csv: 1,500 records, exact 15 columns):\n"
            "• Identifiers & Categories: Customer_ID (CTI-10001..CTI-11500), Age_Group (18-25, 26-35, 36-50, 51+), Region (North, South, West, East), Customer_Segment (Retail, SMB, Enterprise).\n"
            "• Behavioural & Financial Predictors (10 numeric): Tenure_Months, Monthly_Spend_INR, Transactions_90D, Support_Tickets_90D, Avg_Response_Hours, Satisfaction_Score (1-5), App_Logins_30D, Days_Since_Last_Purchase, Discount_Usage_Pct, Payment_Failures_90D.\n"
            "• Target Variable: Churned (Yes/No binary classification label).",
            [],
        ),
        62: (
            "Plausible Customer Behaviour Associations (Correlation without Assuming Causality):\n"
            f"• Customer_Segment & Satisfaction_Score: Retail accounts ({c_segs['Retail']['churn_rate_pct']}% churn) and low-satisfaction ratings 1-2 ({sat_segs['1-2 (Low)']['churn_rate_pct']}%) show stark churn elevation compared with Enterprise ({c_segs['Enterprise']['churn_rate_pct']}%) and satisfied users 4-5 ({sat_segs['4-5 (High)']['churn_rate_pct']}%).\n"
            f"• Service Friction & Billing Failures: Accounts with 3+ Support_Tickets_90D ({tk_segs['3+ Tickets']['churn_rate_pct']}% churn) and 2+ Payment_Failures_90D ({pf_segs['2+ Failures']['churn_rate_pct']}%) co-occur strongly with cancellations, though external market alternatives may also influence both.",
            [],
        ),
        68: (
            "Data-Quality, Imputation & Leakage Issues Identified:\n"
            f"• Missing Values: Profiling (eda_summary.json) detected {eda['missing_values']['Satisfaction_Score']} nulls in Satisfaction_Score (2.40%), {eda['missing_values']['Avg_Response_Hours']} in Avg_Response_Hours (1.73%), and {eda['missing_values']['Discount_Usage_Pct']} in Discount_Usage_Pct (1.40%), with 0 duplicate rows or duplicate Customer_IDs.\n"
            f"• Class Distribution: {eda['churned_customers']} Yes ({eda['overall_churn_rate_pct']}%) vs {eda['retained_customers']} No ({eda['retention_rate_pct']}%), requiring stratified sampling plus balanced F1/Recall evaluation.\n"
            "• Identifier & Target Separation: Customer_ID has zero generalisable signal and Churned is the supervised target; both are explicitly excluded from predictors in src/features.py.",
            [],
        ),

        # Activity 4: Exploratory Business Analytics
        75: (
            f"Overall & Segment Churn Comparison (n = {eda['total_customers']}):\n"
            f"• Overall Churn Rate: {eda['overall_churn_rate_pct']}% ({eda['churned_customers']} Yes / {eda['retained_customers']} No; Retention Rate = {eda['retention_rate_pct']}%).\n"
            f"• Customer_Segment: Retail = {c_segs['Retail']['churn_rate_pct']}% ({c_segs['Retail']['churned_customers']}/{c_segs['Retail']['total_customers']}) | SMB = {c_segs['SMB']['churn_rate_pct']}% ({c_segs['SMB']['churned_customers']}/{c_segs['SMB']['total_customers']}) | Enterprise = {c_segs['Enterprise']['churn_rate_pct']}% ({c_segs['Enterprise']['churned_customers']}/{c_segs['Enterprise']['total_customers']}).\n"
            f"• Satisfaction, Tenure, Tickets & Region: Low Satisfaction (1-2) = {sat_segs['1-2 (Low)']['churn_rate_pct']}% vs High (4-5) = {sat_segs['4-5 (High)']['churn_rate_pct']}%; 0-6m tenure = {t_segs['0-6m']['churn_rate_pct']}% vs 25m+ = {t_segs['25m+']['churn_rate_pct']}%; 3+ Tickets = {tk_segs['3+ Tickets']['churn_rate_pct']}%; East region highest at {reg_segs['East']['churn_rate_pct']}%.",
            [],
        ),
        81: (
            f"Churn Rate Calculation & Financial Exposure:\n"
            f"• Overall Formula: Churn Rate = ({eda['churned_customers']} / {eda['total_customers']}) x 100 = {eda['overall_churn_rate_pct']}%\n"
            f"• Segment Examples: Retail = ({c_segs['Retail']['churned_customers']} / {c_segs['Retail']['total_customers']}) x 100 = {c_segs['Retail']['churn_rate_pct']}% | SMB = ({c_segs['SMB']['churned_customers']} / {c_segs['SMB']['total_customers']}) x 100 = {c_segs['SMB']['churn_rate_pct']}% | Enterprise = ({c_segs['Enterprise']['churned_customers']} / {c_segs['Enterprise']['total_customers']}) x 100 = {c_segs['Enterprise']['churn_rate_pct']}%.\n"
            f"• Monthly Revenue at Risk: Sum of Monthly_Spend_INR across {eda['churned_customers']} churned customers = INR {eda['monthly_revenue_at_risk_inr']:,.2f} (Portfolio avg spend: INR {eda['avg_monthly_spend_inr']:,.2f}).",
            [],
        ),
        87: (
            "Two Visualisations Generated (src/eda.py -> outputs/):\n"
            f"• Visualisation 1 (eda_segment_churn.png): Highlights steep churn disparity across Customer_Segment (Retail {c_segs['Retail']['churn_rate_pct']}% vs Enterprise {c_segs['Enterprise']['churn_rate_pct']}%) and Satisfaction_Score (Low 1-2 at {sat_segs['1-2 (Low)']['churn_rate_pct']}% vs High 4-5 at {sat_segs['4-5 (High)']['churn_rate_pct']}%).\n"
            f"• Visualisation 2 (eda_engagement_churn.png): Demonstrates early-tenure vulnerability (0-6m at {t_segs['0-6m']['churn_rate_pct']}% vs 25m+ at {t_segs['25m+']['churn_rate_pct']}%) and support overload (3+ tickets at {tk_segs['3+ Tickets']['churn_rate_pct']}% vs 0 tickets at {tk_segs['0 Tickets']['churn_rate_pct']}%).",
            [BASE_DIR / "outputs" / "eda_segment_churn.png", BASE_DIR / "outputs" / "eda_engagement_churn.png"],
        ),

        # Activity 5: Feature Preparation
        94: (
            "Required Preprocessing Transformations (ColumnTransformer in src/features.py):\n"
            "• Numeric Pipeline (10 features: Tenure_Months, Monthly_Spend_INR, Transactions_90D, Support_Tickets_90D, Avg_Response_Hours, Satisfaction_Score, App_Logins_30D, Days_Since_Last_Purchase, Discount_Usage_Pct, Payment_Failures_90D) -> SimpleImputer(strategy='median') + StandardScaler().\n"
            "• Categorical Pipeline (3 features: Age_Group, Region, Customer_Segment) -> SimpleImputer(strategy='most_frequent') + OneHotEncoder(handle_unknown='ignore', sparse_output=False).",
            [],
        ),
        100: (
            "Encoding, Missing Values, Scaling & Leakage Prevention:\n"
            "• Missing Values: Median imputation safely handles skewed gaps in Satisfaction_Score, Avg_Response_Hours, and Discount_Usage_Pct without dropping rows.\n"
            "• Encoding & Scaling: OneHotEncoder prevents false ordinal assumptions across nominal regions/segments, while StandardScaler normalises spend (INR) and count scales cleanly for linear comparison.\n"
            "• Leakage Prevention: The 80/20 stratified train-test split happens BEFORE fitting the ColumnTransformer so test-fold statistics never leak into imputation or scaling parameters.",
            [],
        ),
        106: (
            "Excluded Variables & Rationale (src/features.py):\n"
            "• Customer_ID: Listed in EXCLUDED_COLUMNS because CTI-10001..CTI-11500 is an arbitrary surrogate key with zero predictive validity on unseen accounts.\n"
            "• Churned: Mapped via encode_target() (Yes->1, No->0) strictly into target vector y outside the 13-column predictor matrix X.",
            [],
        ),

        # Activity 6: Machine Learning Model Development
        113: (
            f"Selected Classification Algorithm: {metrics['selected_model']} (200 trees, max_depth=10, min_samples_leaf=4, class_weight='balanced') inside sklearn Pipeline (models/churn_model.joblib).\n"
            f"• Suitability: Compared on the same 80/20 holdout split against LogisticRegression, RandomForestClassifier achieved higher F1-score ({m['f1_score']:.4f} vs {lr_m['f1_score']:.4f}), higher Recall ({m['recall'] * 100:.2f}% vs {lr_m['recall'] * 100:.2f}%), and higher Accuracy ({m['accuracy'] * 100:.2f}% vs {lr_m['accuracy'] * 100:.2f}%), naturally capturing non-linear threshold effects across spend, CSAT, and SLA hours.",
            [],
        ),
        119: (
            "Model Comparison (Interpretability, Data Type & Complexity):\n"
            f"• Interpretability & Top Drivers (feature_importance.png): LogisticRegression yields linear coefficients (ROC-AUC {lr_m['roc_auc']:.4f}), whereas RandomForest provides Gini feature rankings led by {top_drivers[0]['feature']} ({top_drivers[0]['importance']:.4f}), {top_drivers[1]['feature']} ({top_drivers[1]['importance']:.4f}), {top_drivers[2]['feature']} ({top_drivers[2]['importance']:.4f}), and {top_drivers[3]['feature']} ({top_drivers[3]['importance']:.4f}).\n"
            "• Tabular Fit: Tree ensembles handle non-linear interactions between high Support_Tickets_90D, slow Avg_Response_Hours, and Retail spend tiers smoothly on mixed tabular features.",
            [BASE_DIR / "outputs" / "feature_importance.png"],
        ),
        125: (
            f"Train-Test Split Strategy & Rationale:\n"
            f"• Split: 80/20 Stratified Train-Test Split (train_rows = {split['train_rows']}, test_rows = {split['test_rows']}, random_state = {split['random_state']}).\n"
            f"• Rationale: Stratification preserves the exact {split['train_churn_rate_pct']}% churn prevalence across both partitions before any preprocessing fits, ensuring unbiased evaluation on unseen accounts.",
            [],
        ),

        # Activity 7: Model Evaluation & Interpretation
        132: (
            f"Test-Set Evaluation Metrics ({metrics['selected_model']}, Test n={split['test_rows']}):\n"
            f"• Accuracy: {m['accuracy'] * 100:.2f}% ({m['accuracy']:.4f})\n"
            f"• Precision: {m['precision'] * 100:.2f}% ({m['precision']:.4f})  |  Recall: {m['recall'] * 100:.2f}% ({m['recall']:.4f})\n"
            f"• F1-Score: {m['f1_score'] * 100:.2f}% ({m['f1_score']:.4f})  |  ROC-AUC: {m['roc_auc']:.4f}\n"
            f"(Baseline LogisticRegression comparison: Acc={lr_m['accuracy']:.4f}, Prec={lr_m['precision']:.4f}, Rec={lr_m['recall']:.4f}, F1={lr_m['f1_score']:.4f}, AUC={lr_m['roc_auc']:.4f}).",
            [],
        ),
        138: (
            f"Confusion Matrix Analysis (outputs/confusion_matrix.png, Test n={split['test_rows']}):\n"
            f"• True Negative (TN = {cm['tn']}): Retained customers correctly classified as safe (No).\n"
            f"• False Positive (FP = {cm['fp']}): Retained customers flagged for preventive outreach (false alarm).\n"
            f"• False Negative (FN = {cm['fn']}): Churned customers missed by the model.\n"
            f"• True Positive (TP = {cm['tp']}): Actual churners caught ({cm['tp']} of {cm['tp'] + cm['fn']} churners = {m['recall'] * 100:.2f}% recall).",
            [BASE_DIR / "outputs" / "confusion_matrix.png"],
        ),
        144: (
            f"Most Costly Error Type: False Negative (FN = {cm['fn']}) is substantially costlier than False Positive (FP = {cm['fp']}).\n"
            f"• Business Rationale: A False Negative loses an active customer worth ~INR {eda['avg_monthly_spend_inr']:,.2f}/month plus replacement acquisition cost with zero warning. A False Positive costs only a low-cost proactive check-in or retention offer to an already loyal account. Balanced class weights keep Recall high ({m['recall'] * 100:.2f}%).",
            [],
        ),

        # Activity 8: Software & Data Architecture
        151: (
            "Major Software Components & Data Flow (docs/architecture_diagram.png):\n"
            "1. Presentation Layer (frontend/src/ — React 18 MVI SPA): 11-screen interface built on Model-View-Intent unidirectional state (state.js, intents.js, reducer.js, store.jsx) with Obsidian Midnight & Daylight Slate themes plus Ctrl/Cmd+K quick navigation.\n"
            "2. API & Validation Layer (app/main.py): FastAPI validates all 14 Data Dictionary feature inputs via Pydantic, mounts the compiled Vite frontend bundle, and delegates scoring and CRUD calls.\n"
            "3. ML & Retention Service (src/inference.py, src/retention.py): Scores single and vectorised batch inputs with RandomForestClassifier (models/churn_model.joblib) and generates tailored playbooks.\n"
            "4. Data & Evidence Layer (src/storage.py, data/retention.db, outputs/*.json, docs/*.xlsx): Persists 1,500 customer profiles, prediction audit logs, retention campaigns, and official evidence metrics.",
            [BASE_DIR / "docs" / "architecture_diagram.png"],
        ),
        157: (
            "Separation of Responsibilities Across Three Tiers:\n"
            "• Presentation Tier (frontend/src/ React MVI): Strictly handles View rendering and Intent dispatching via services/apiClient.js with zero direct SQL or model deserialisation.\n"
            "• Service & Inference Tier (app/main.py, src/inference.py, src/retention.py): Owns schema bounds, churn probability prediction, risk-tier assignment, and retention action rules.\n"
            "• Storage Tier (src/storage.py, data/retention.db, models/churn_model.joblib): Encapsulates SQLite schema validation, campaign state transitions, and model artefact caching.",
            [],
        ),
        163: (
            "API & Module Boundaries Improving Maintainability:\n"
            "• Explicit REST Contracts: GET /health, GET /api/analytics, GET /api/cohorts, GET /api/customers (segment/region/age filters), POST /api/predict, POST /api/predict-batch & /api/predict-batch-csv, CRUD /api/campaigns, GET /api/predictions, GET /api/ops-status.\n"
            "• Independent Modules: Swapping the sklearn model in src/train.py or upgrading SQLite to managed PostgreSQL in src/storage.py leaves the React UI and REST contracts untouched.",
            [],
        ),

        # Activity 9: Application Prototype Development
        170: (
            "Implemented Features in the Working 11-Screen React MVI Prototype (live at https://customertech-india.onrender.com and http://127.0.0.1:8000):\n"
            "• Analytics Screens (01-04): Executive Overview KPIs & Donut gauge, 1,500-row searchable Customer Directory with 15-field 360° drawer, 7-dimension EDA Explorer, and Tenure x Customer_Segment Cohort Heatmap + ROI Simulator.\n"
            "• Prediction & Action Screens (05-07): Single-Customer Churn Simulator (14 feature fields + SVG risk gauge), Vectorised Batch CSV Scoring Studio, and SQLite Retention Playbooks CRUD workflow.\n"
            "• Engineering & Ownership Screens (08-11): ML Model Lab (benchmarks + FN/FP cost calculator), Architecture & Data Dictionary Quality profiler, Cloud Ops & Pytest Evidence, and Copyright & Credits (Bikramjit Singh).",
            [BASE_DIR / "docs" / "dashboard_screenshot.png"],
        ),
        176: (
            "Feature-to-Requirement ID Traceability Mapping:\n"
            "• Executive KPI Cards, Segment Concentration & Cohort Matrix (GET /api/analytics, /api/cohorts) -> FR-01\n"
            "• 14-Field Churn Simulator Form & CSV Batch Upload with Pydantic Ranges (POST /api/predict, /api/predict-batch-csv) -> FR-02\n"
            "• Calibrated Probability, Predicted Churned (Yes/No), Risk Tier, Recommended Playbooks & Audit Log -> FR-03\n"
            "• Cached Startup Pipeline & /health Readiness -> NFR-01  |  Anonymised CTI IDs & Masked Secret Ops View -> NFR-02",
            [],
        ),
        182: (
            "End-to-End User Workflow (Customer Attributes -> Prediction -> Action):\n"
            "1. Analyst opens Churn Risk Simulator (Screen 05), picks an existing customer profile (GET /api/customers) or loads the High-Risk Preset (PRESET-HIGH: Retail, Tenure_Months=2, Monthly_Spend_INR=750, Support_Tickets_90D=5, Avg_Response_Hours=36, Satisfaction_Score=1, Payment_Failures_90D=3).\n"
            "2. Submitting fires POST /api/predict; FastAPI validates all 14 Data Dictionary feature inputs and runs the cached RandomForestClassifier pipeline.\n"
            "3. Verified Live Result: Returns 96.33% churn probability, High Risk tier, Predicted_Churn = Yes, 6 diagnostic risk signals, 6 prioritised retention actions, and writes an entry to SQLite prediction_logs.",
            [],
        ),

        # Activity 10: Cloud-Native Design & Packaging
        189: (
            "Containerisation & Cloud Deployment (Multi-Stage Dockerfile, render.yaml & docker-compose.yml):\n"
            "• Stage 1 (node:20-alpine) builds frontend/dist (vite build); Stage 2 (python:3.11-slim) installs pinned Python dependencies, runs src.eda and src.train cleanly inside the target container to prevent cross-version sklearn unpickle drift, copies frontend/dist, switches to non-root appuser, and binds uvicorn dynamically to PORT.\n"
            "• Deployed via Render Blueprint (render.yaml, Free Docker Web Service, healthCheckPath: /health) at https://customertech-india.onrender.com (source code at https://github.com/bikramjit-singh640/CustomerTechIndia).",
            [],
        ),
        195: (
            "Cloud-Native Workload Component Needs:\n"
            "• Application Service: Stateless FastAPI + Uvicorn worker process serving the compiled React SPA and REST API.\n"
            "• Model Artefact: Immutable models/churn_model.joblib compiled during Docker build per release version.\n"
            "• Environment Config: src/config.py reads APP_ENV, APP_PORT, MODEL_PATH, DB_PATH, HIGH_RISK_THRESHOLD, and MEDIUM_RISK_THRESHOLD from environment variables (.env.example).\n"
            "• Persistent Storage: ./data (customertech_churn.csv & retention.db) and ./outputs mounted via volume in docker-compose.yml.",
            [],
        ),
        201: (
            "Scalability, Secrets Management & Monitoring Design:\n"
            "• Scalability: Stateless REST inference allows horizontal replica scaling behind a reverse proxy when SQLite is replaced by managed PostgreSQL via environment config.\n"
            "• Secrets Protection: Sensitive tokens stay outside Git (.gitignore/.dockerignore), injected via Render/Docker env vars, and masked as ***MASKED*** in GET /api/ops-status.\n"
            "• Health & Auditability: Dockerfile HEALTHCHECK and Render monitor GET /health for model_loaded + database_ready alongside structured Python logs and SQLite prediction_logs.",
            [],
        ),

        # Activity 11: Testing & Validation
        208: (
            "Automated Functional Test Suite Execution (pytest -v tests/test_platform.py -> 10/10 PASSED in 1.96s, outputs/test_report.txt):\n"
            "• TC-01 & TC-02: GET /health readiness, GET /api/analytics KPIs, and GET /api/cohorts 12-cell matrix.\n"
            "• TC-03, TC-04 & TC-05: High-risk Retail vs Low-risk Enterprise prediction + retention actions, and HTTP 422 range validation.\n"
            "• TC-06 & TC-07: Filtered Retail pagination (756 matching rows), Customer_ID lookup, audit logs, and Customer_ID/Churned leakage exclusion.\n"
            "• TC-08, TC-09 & TC-10: Batch JSON (with None optional numerics) + CSV upload scoring, Retention Playbooks CRUD, and ***MASKED*** ops + UI verification.",
            [],
        ),
        214: (
            "Expected vs Actual Test Verification (matched against docs/BCA-S6-MAJOR-AI-001_Evidence_Tracker.xlsx):\n"
            f"• TC-01 (/health) & TC-02 (/analytics, /cohorts): Expected HTTP 200, 1,500 rows, 12 cells -> Actual HTTP 200, F1={m['f1_score']:.4f} [PASS]\n"
            "• TC-03 & TC-04 (Risk Scoring): Expected High >= 0.65 & Low < 0.35 -> Actual PRESET-HIGH 96.33% & TEST-HIGH-01 High; TEST-LOW-01 Low [PASS]\n"
            "• TC-05 (Invalid Input -> HTTP 422), TC-06 (756 Retail rows & Audit Log), TC-07 (13 Clean Predictors Only): All [PASS]\n"
            "• TC-08 (Batch 25 Sample Accounts & CSV Upload), TC-09 (Campaign Retained Transition), TC-10 (Ops Masked Secret & SPA): All [PASS]",
            [],
        ),
        220: (
            "Defects & Limitations Observed During Testing + Resolution:\n"
            "• Missing Numeric Guardrails & Cross-Platform Sklearn Unpickle Fix: Raw null Satisfaction_Score / Avg_Response_Hours values triggered null-handling edge cases in retention rule formatting, and local macOS vs Linux Docker sklearn versions differed during cloud deploy. Resolved via safe NaN checks in src/retention.py, median imputation in ColumnTransformer, auto-rebuilding legacy local SQLite schemas in src/storage.py, and training inside Dockerfile.\n"
            f"• Documented Academic Limitation: Predictions achieve {m['accuracy'] * 100:.2f}% accuracy on an anonymised 1,500-row synthetic snapshot and serve strictly as decision support rather than guaranteed outcomes.",
            [],
        ),

        # Activity 12: Final Demonstration & Recommendations
        227: (
            "Three Evidence-Based Findings:\n"
            "1. Retail segment accounts and low Satisfaction_Score ratings (1-2) account for the steepest churn concentration across CustomerTech India.\n"
            "2. Frequent Support_Tickets_90D (3+), slow Avg_Response_Hours, early tenure (0-6m), and Payment_Failures_90D (2+) strongly compound attrition risk.\n"
            f"3. RandomForestClassifier achieves balanced {m['recall'] * 100:.2f}% Recall and {m['precision'] * 100:.2f}% Precision, enabling focused retention interventions.",
            [],
        ),
        233: (
            "Supporting Metrics, Visualisations, Model & Test Evidence per Finding:\n"
            f"• Finding 1 Evidence: eda_segment_churn.png & eda_summary.json show Retail churn at {c_segs['Retail']['churn_rate_pct']}% ({c_segs['Retail']['churned_customers']}/{c_segs['Retail']['total_customers']}) vs Enterprise {c_segs['Enterprise']['churn_rate_pct']}%, and Satisfaction 1-2 at {sat_segs['1-2 (Low)']['churn_rate_pct']}% vs 4-5 at {sat_segs['4-5 (High)']['churn_rate_pct']}%.\n"
            f"• Finding 2 Evidence: eda_engagement_churn.png & eda_summary.json show 0-6m tenure at {t_segs['0-6m']['churn_rate_pct']}%, 3+ tickets at {tk_segs['3+ Tickets']['churn_rate_pct']}%, and 2+ payment failures at {pf_segs['2+ Failures']['churn_rate_pct']}%; Monthly Revenue at Risk = INR {eda['monthly_revenue_at_risk_inr']:,.2f}.\n"
            f"• Finding 3 Evidence: Test n=300 RandomForestClassifier metrics: Accuracy={m['accuracy'] * 100:.2f}%, Precision={m['precision'] * 100:.2f}%, Recall={m['recall'] * 100:.2f}%, F1={m['f1_score']:.4f}, ROC-AUC={m['roc_auc']:.4f} (confusion_matrix.png & feature_importance.png); 10/10 pytest cases PASS.",
            [],
        ),
        239: (
            "Three Business Retention Actions:\n"
            "1. Launch a 30-day onboarding & loyalty-discount recovery program targeting 0-6m Retail and heavy-discount accounts showing declining App_Logins_30D.\n"
            "2. Trigger an <= 8h Tier-2 support SLA escalation whenever Support_Tickets_90D >= 3 or Satisfaction_Score <= 2.\n"
            "3. Send instant UPI AutoPay recovery links with a small billing credit whenever Payment_Failures_90D >= 1.\n"
            "Two Future Technical Enhancements:\n"
            "1. Migrate SQLite persistence to managed PostgreSQL and add webhook integration with CRM ticketing systems.\n"
            "2. Add scheduled drift monitoring on prediction_logs plus per-prediction SHAP feature contribution charts.",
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
    for idx, val in enumerate(build_evidence_items(), start=1):
        _set_cell_text(t_evidence.rows[idx].cells[1], val)

    # 3. Fill Final Findings & Recommendations Table (Table 5)
    t_findings = doc.tables[5]
    for idx, (f_txt, e_txt, r_txt, o_txt) in enumerate(build_final_findings(eda, metrics), start=1):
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
    for start_idx in sorted(answers.keys(), reverse=True):
        answer_text, img_paths = answers[start_idx]
        p_first = doc.paragraphs[start_idx]
        p_second = doc.paragraphs[start_idx + 1]
        p_third = doc.paragraphs[start_idx + 2]

        for r in p_first.runs:
            r.text = ""
        run = p_first.runs[0] if p_first.runs else p_first.add_run()
        run.text = answer_text
        run.font.name = "Times New Roman"
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x11, 0x18, 0x27)
        p_first.paragraph_format.space_before = Pt(3)
        p_first.paragraph_format.space_after = Pt(5)

        for img_path in reversed(img_paths):
            _insert_paragraph_after(p_first, image_path=img_path, width_in=5.7)

        to_remove.extend([p_second, p_third])

    for p in to_remove:
        _remove_paragraph(p)

    doc.save(str(OUTPUT_DOCX_PATH))
    print(f"Saved completed workbook to {OUTPUT_DOCX_PATH}")


if __name__ == "__main__":
    main()
