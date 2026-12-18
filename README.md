# AI-Powered Customer Intelligence and Retention Platform (`BCA-S6-MAJOR-AI-001`)

**Author:** Bikramjit Singh | **UID:** `O24BCA160134` | **Program:** UG – BCA (Semester 6, Batch 2024–2027)  
**Case Client:** CustomerTech India | **Integrated Subjects:** Business Analytics, Software Engineering, Machine Learning, Cloud-Native Development

---

## Project Overview
CustomerTech India lacks a unified platform to identify churn risk, explain customer behaviour, and trigger timely retention interventions. This application delivers a full-stack academic prototype combining:
- **Exploratory Business Analytics (`src/eda.py`):** Profiles 1,500 anonymised customer accounts (`29.27%` overall churn rate; `INR 506,629.22` monthly revenue at risk), analyses churn across 7 segments plus Tenure × Contract cohorts, and exports diagnostic charts.
- **Leakage-Free ML Pipeline (`src/features.py`, `src/train.py`):** Drops identifier (`customer_id`) and post-churn leakage (`exit_survey_sent`) fields, performs an 80/20 stratified train-test split before preprocessing, compares `LogisticRegression` vs `RandomForestClassifier`, and saves the winning `LogisticRegression` pipeline (`Recall = 84.09%`, `F1 = 0.6520`, `ROC-AUC = 0.8585`).
- **React 18 MVI Frontend (`frontend/src/`):** Structured using **Model–View–Intent (MVI)** unidirectional state management (`mvi/state.js`, `mvi/intents.js`, `mvi/reducer.js`, `mvi/store.jsx`), featuring an Obsidian Midnight / Daylight Slate dual theme, `⌘K` quick-jump command palette, and **11 screens**:
  1. Executive Overview
  2. Customer Directory (1,500 SQLite records + 360° Drawer)
  3. EDA & Segments
  4. Revenue & Cohorts (Heatmap + ROI Simulator)
  5. Churn Risk Simulator (SVG Gauge + Retention Actions)
  6. Batch CSV Scoring Studio
  7. Retention Playbooks (SQLite CRUD)
  8. ML Model Lab
  9. Architecture & Data Quality
  10. Cloud Ops & Test Evidence
  11. Copyright & Credits (`© 2026 Bikramjit Singh`)
- **FastAPI REST Backend & SQLite (`app/main.py`, `src/storage.py`):** Clean API boundaries (`/health`, `/api/analytics`, `/api/cohorts`, `/api/customers`, `/api/predict`, `/api/predict-batch`, `/api/predict-batch-csv`, `/api/campaigns`, `/api/ops-status`) serving the compiled React SPA.
- **Multi-Stage Cloud-Native Packaging (`Dockerfile`, `docker-compose.yml`):** Node 20 frontend builder stage into a non-root `python:3.11-slim` runtime container with `/health` probing, environment-driven secrets, and persistent volume mounts.

---

## Repository Structure

```text
.
├── frontend/                           # React 18 + Vite 5 MVI Frontend
│   ├── src/
│   │   ├── mvi/                        # state.js, intents.js, reducer.js, store.jsx
│   │   ├── services/apiClient.js       # FastAPI REST client
│   │   ├── components/                 # Sidebar, Topbar, Drawer, CommandPalette, UI widgets
│   │   ├── screens/                    # 11 modular screen components
│   │   └── styles/theme.css            # Obsidian & Daylight dual-theme styles
│   ├── package.json
│   └── vite.config.js
├── app/
│   └── main.py                         # FastAPI service, Pydantic schemas & SPA mount
├── data/
│   ├── customertech_churn.csv          # Anonymised 1,500-customer dataset
│   └── retention.db                    # SQLite DB (customers, prediction_logs, campaigns)
├── docs/
│   ├── architecture_diagram.png        # 3-tier + multi-stage container diagram
│   ├── dashboard_screenshot.png        # Live UI verification screenshot
│   ├── requirements_and_tests.md       # FR/NFR specs, traceability & test matrix
│   └── MCQ_Study_Guide.md              # 50-MCQ exam preparation notes
├── models/
│   └── churn_model.joblib              # Serialised sklearn ColumnTransformer + LogisticRegression
├── outputs/
│   ├── eda_summary.json                # Full EDA, segment & cohort metrics
│   ├── eda_contract_churn.png          # Chart 1: Contract & Payment churn comparison
│   ├── eda_engagement_churn.png        # Chart 2: Tenure & Support Tickets churn impact
│   ├── model_metrics.json              # Candidate comparison & test evaluation metrics
│   ├── confusion_matrix.png            # Confusion matrix plot (Test n=300)
│   ├── feature_importance.png          # Top 10 predictive log-odds drivers
│   └── test_report.txt                 # Automated pytest execution output
├── src/
│   ├── config.py                       # Environment-based configuration loader
│   ├── generate_data.py                # Deterministic dataset generator (seed=42)
│   ├── eda.py                          # Profiling, cohort matrix & visualisations
│   ├── features.py                     # Leakage-free preprocessing pipeline
│   ├── train.py                        # Model comparison, evaluation & artefact export
│   ├── inference.py                    # Single & vectorised batch scoring service
│   ├── retention.py                    # Business rule engine for retention actions
│   ├── storage.py                      # SQLite persistence layer
│   └── generate_diagram.py             # Architecture diagram generator
├── tests/
│   └── test_platform.py                # 10 automated functional tests
├── Dockerfile                          # Multi-stage Node 20 -> Python 3.11-slim build
├── docker-compose.yml
├── .env.example
├── requirements.txt
└── BCA-S6-MAJOR-AI-001_Workbook_Completed.docx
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

### Development Mode (Hot Reload)
Run FastAPI on port `8000` (`uvicorn app.main:app --reload`) and Vite dev server on port `5173` (`cd frontend && npm run dev`).

### Free Cloud Deployment (Render Blueprint)

Click below to deploy directly from GitHub using `render.yaml` (free tier, multi-stage Docker):

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/bikramjit-singh640/CustomerTechIndia)

### Container Deployment Reference (Docker)

```bash
cp .env.example .env
docker compose up --build -d
curl http://127.0.0.1:8000/health
```

---

© 2026 **Bikramjit Singh** (`O24BCA160134`). Submitted for academic evaluation under BCA Semester 6 Major Project (`BCA-S6-MAJOR-AI-001`).
