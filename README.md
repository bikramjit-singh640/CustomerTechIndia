# AI-Powered Customer Intelligence and Retention Platform (`BCA-S6-MAJOR-AI-001`)

**Author:** Bikramjit Singh | **UID:** `O24BCA160134` | **Program:** UG – BCA (Semester 6, Batch 2024–2027)  
**Case Client:** CustomerTech India | **Live Demo:** https://customertech-india.onrender.com  
**Integrated Subjects:** Business Analytics, Software Engineering, Machine Learning, Cloud-Native Development

---

## Project Overview
CustomerTech India lacks a unified platform to identify churn risk, explain customer behaviour, and trigger timely retention interventions. This application delivers a full-stack academic prototype strictly aligned with the official `Data Dictionary` (`docs/Data_Dictionary.xlsx`) and `Student Project Development Guide`:
- **Exploratory Business Analytics (`src/eda.py`):** Profiles 1,500 anonymised customer accounts across all 15 official columns (`58.0%` overall churn rate; `INR 1,352,093.18` monthly revenue at risk; `INR 2,336.49` avg spend), analyses churn across `Customer_Segment` (`Retail` `79.37%`, `SMB` `46.07%`, `Enterprise` `18.08%`), `Satisfaction_Score`, `Tenure_Months`, `Support_Tickets_90D`, `Payment_Failures_90D`, `Region`, and `Age_Group`, plus a `Tenure × Customer_Segment` cohort matrix.
- **Leakage-Free ML Pipeline (`src/features.py`, `src/train.py`):** Drops identifier (`Customer_ID`) and target (`Churned` `Yes`/`No`), performs an 80/20 stratified train-test split before imputation/scaling/encoding, compares `LogisticRegression` vs `RandomForestClassifier`, and persists the winning `RandomForestClassifier` pipeline (`Accuracy = 80.33%`, `Precision = 83.24%`, `Recall = 82.76%`, `F1 = 0.8300`, `ROC-AUC = 0.8676`).
- **React 18 MVI Frontend (`frontend/src/`):** Structured using **Model–View–Intent (MVI)** unidirectional state management (`mvi/state.js`, `mvi/intents.js`, `mvi/reducer.js`, `mvi/store.jsx`), featuring an Obsidian Midnight / Daylight Slate dual theme, `⌘K` quick-jump command palette, and **11 screens**:
  1. Executive Overview
  2. Customer Directory (1,500 SQLite records + 360° Drawer)
  3. EDA & Segments
  4. Revenue & Cohorts (`Tenure × Customer_Segment` Heatmap + ROI Simulator)
  5. Churn Risk Simulator (14 Feature Inputs + SVG Gauge + Retention Actions)
  6. Batch CSV Scoring Studio
  7. Retention Playbooks (SQLite CRUD)
  8. ML Model Lab
  9. Architecture & Data Quality
  10. Cloud Ops & Test Evidence
  11. Copyright & Credits (`© 2026 Bikramjit Singh`)
- **FastAPI REST Backend & SQLite (`app/main.py`, `src/storage.py`):** Clean API boundaries (`/health`, `/api/analytics`, `/api/cohorts`, `/api/customers`, `/api/predict`, `/api/predict-batch`, `/api/predict-batch-csv`, `/api/campaigns`, `/api/ops-status`) serving the compiled React SPA.
- **Multi-Stage Cloud-Native Packaging (`Dockerfile`, `docker-compose.yml`, `render.yaml`):** Node 20 frontend builder stage into a non-root `python:3.11-slim` runtime container with `/health` probing, environment-driven secrets, and container-native sklearn pipeline compilation.

---

## Repository Structure

```text
.
├── frontend/                                   # React 18 + Vite 5 MVI Frontend
│   ├── src/
│   │   ├── mvi/                                # state.js, intents.js, reducer.js, store.jsx
│   │   ├── services/apiClient.js               # FastAPI REST client
│   │   ├── components/                         # Sidebar, Topbar, CustomerDrawer, CommandPalette, UI
│   │   ├── screens/                            # 11 modular screen components
│   │   └── styles/theme.css                    # Obsidian & Daylight dual-theme styles
│   ├── package.json
│   └── vite.config.js
├── app/
│   └── main.py                                 # FastAPI service, Pydantic schemas & SPA mount
├── data/
│   └── customertech_churn.csv                  # Anonymised 1,500-customer, 15-column dataset
├── docs/
│   ├── Data_Dictionary.xlsx                    # Official 15-column Data Dictionary schema
│   ├── BCA-S6-MAJOR-AI-001_Evidence_Tracker.xlsx # Official 3-sheet Requirements/Tests/Model tracker
│   ├── architecture_diagram.png                # 3-tier + multi-stage container diagram
│   ├── dashboard_screenshot.png                # Live UI verification screenshot
│   └── requirements_and_tests.md               # FR/NFR specs, traceability & test matrix
├── models/
│   └── churn_model.joblib                      # Serialised ColumnTransformer + RandomForestClassifier
├── outputs/
│   ├── eda_summary.json                        # Full EDA, segment & cohort metrics
│   ├── eda_segment_churn.png                   # Chart 1: Customer_Segment & Satisfaction_Score churn
│   ├── eda_engagement_churn.png                # Chart 2: Tenure_Months & Support_Tickets_90D impact
│   ├── model_metrics.json                      # Candidate comparison & test evaluation metrics
│   ├── confusion_matrix.png                    # Confusion matrix plot (Test n=300)
│   ├── feature_importance.png                  # Top 10 Gini feature importance drivers
│   └── test_report.txt                         # Automated pytest execution output (10/10 passed)
├── src/
│   ├── config.py                               # Environment-based configuration loader
│   ├── generate_data.py                        # Deterministic Data Dictionary CSV generator (seed=42)
│   ├── eda.py                                  # Profiling, cohort matrix & visualisations
│   ├── features.py                             # Leakage-free preprocessing pipeline
│   ├── train.py                                # Model comparison, evaluation & artefact export
│   ├── inference.py                            # Single & vectorised batch scoring service
│   ├── retention.py                            # Business rule engine for retention actions
│   ├── storage.py                              # SQLite persistence layer
│   ├── fill_excel_tracker.py                   # Populates official 3-sheet Excel evidence tracker
│   ├── fill_workbook.py                        # Populates official Student Project Workbook (.docx)
│   └── export_pdf.py                           # Renders print-ready Student Project Workbook (.pdf)
├── tests/
│   └── test_platform.py                        # 10 automated functional tests (pytest)
├── Dockerfile                                  # Multi-stage Node 20 -> Python 3.11-slim build
├── docker-compose.yml
├── render.yaml
├── .env.example
├── requirements.txt
├── BCA-S6-MAJOR-AI-001_Workbook_Completed.docx
└── BCA-S6-MAJOR-AI-001_Workbook_Completed.pdf
```

---

## Local Setup & Execution

```bash
# 1. Backend environment & ML artefacts
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.generate_data
python -m src.eda
python -m src.train

# 2. Build React MVI frontend
cd frontend
npm install
npm run build
cd ..

# 3. Run automated test suite
pytest -v tests/test_platform.py

# 4. Launch FastAPI serving APIs + compiled React MVI SPA
uvicorn app.main:app --host 127.0.0.1 --port 8000
# Open http://127.0.0.1:8000
```

### Free Cloud Deployment (Render Blueprint)
Live URL: https://customertech-india.onrender.com (deployed from `main` via `render.yaml` multi-stage Docker container).

### Container Deployment Reference (Docker)

```bash
cp .env.example .env
docker compose up --build -d
curl http://127.0.0.1:8000/health
```

---

© 2026 **Bikramjit Singh** (`O24BCA160134`). Submitted for academic evaluation under BCA Semester 6 Major Project (`BCA-S6-MAJOR-AI-001`).
