# BCA-S6-MAJOR-AI-001 — 50-MCQ Final Assessment Study Guide

**Assessment Structure (100 Marks Total):**
- **Project-Based MCQs:** 15 questions × 2 marks = **30 marks**
- **Domain MCQs:** 35 questions × 2 marks = **70 marks** (Business Analytics, Software Engineering, Machine Learning, Cloud-Native Development)
- **Total:** 50 questions × 2 marks = **100 marks**

---

## 1. Business Analytics Revision
- **Churn Rate Formula:**
  $$\text{Churn Rate (\%)} = \frac{\text{Churned Customers}}{\text{Total Customers}} \times 100$$
- **Retention Rate:** `100% - Churn Rate (%)`.
- **KPI vs Metric:** A **KPI** (Key Performance Indicator) directly tracks a strategic business goal (e.g., Monthly Churn Rate, Revenue at Risk), whereas a metric can be any operational count.
- **Correlation vs Causation:** Two correlated variables (e.g., high support tickets and high churn) move together, which does **not** automatically prove one caused the other without controlled experiments or domain validation.
- **Segment Analysis:** Breaking aggregate metrics across segments (`Customer_Segment`, `Satisfaction_Score`, `Tenure_Months`, `Payment_Failures_90D`) exposes hidden pockets of risk that overall averages hide (Simpson's paradox awareness).
- **Exploratory Data Analysis (EDA):** Performed *before* modelling to discover missing values, outliers, class imbalance, data types, and segment patterns.

---

## 2. Machine Learning Revision
- **Supervised Binary Classification:** Predicting discrete churn labels (`0 = Retained`, `1 = Churned`) from labelled historical records.
- **Data / Target Leakage:** Including variables unavailable at prediction time (e.g., post-cancellation `exit_survey_sent` or `termination_reason`) or fitting scalers/encoders on the entire dataset *before* splitting train/test. Always split **first**, then fit `ColumnTransformer` on `X_train` only.
- **Non-Predictive Identifiers:** Columns like `Customer_ID` must be dropped so the model does not memorise row IDs instead of learning generalisable patterns.
- **Stratified Train-Test Split:** Preserves the original class proportion (e.g., `58.0%` churn in both train and test sets) across train/test partitions.
- **Class Imbalance Handling:** Accuracy alone is misleading on imbalanced data (predicting everyone "Not Churned" can give >70% accuracy with 0% recall). Use `class_weight="balanced"`, **Recall**, **Precision**, **F1-Score**, and **ROC-AUC**.
- **Confusion Matrix & Error Costs:**
  - **True Positive (TP):** Churned customer correctly flagged as churn.
  - **False Positive (FP):** Retained customer wrongly flagged as churn (extra discount/call cost).
  - **False Negative (FN):** Churned customer missed by model (customer leaves silently -> **most costly error in churn retention**).
  - **True Negative (TN):** Retained customer correctly predicted as safe.
- **Key Classification Formulas:**
  - $\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$
  - $\text{Precision} = \frac{TP}{TP + FP}$ (How many flagged churners actually churned)
  - $\text{Recall (Sensitivity)} = \frac{TP}{TP + FN}$ (How many actual churners the model caught)
  - $\text{F1-Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$
- **Algorithm Trade-offs:**
  - *Logistic Regression:* Linear boundary, fast, coefficients directly interpretable (log-odds), needs numerical feature scaling (`StandardScaler`).
  - *Random Forest:* Non-linear ensemble of decision trees, handles interactions well, scale-invariant, lower direct interpretability than linear coefficients.

---

## 3. Software Engineering Revision
- **Functional vs Non-Functional Requirements:**
  - *Functional (FR):* What the system **does** (e.g., "System predicts churn probability for a submitted customer profile and displays recommended retention actions").
  - *Non-Functional (NFR):* How well the system **performs/qualities** (e.g., latency `< 500ms`, security/no hardcoded secrets, maintainability, availability).
- **Observable System Behaviour:** Requirements written as testable input -> processing -> verifiable output statements.
- **Separation of Concerns / Layered Architecture:**
  - *Presentation / UI Layer* (`frontend/src/` React 18 MVI) handles display & user input.
  - *API / Business Logic & ML Service* (`app/main.py`, `src/inference.py`, `src/retention.py`) handles schema validation, prediction, and retention rules.
  - *Persistence / Data Layer* (`src/storage.py`, SQLite DB, `.joblib` artefact) manages durable storage.
- **REST API Boundaries & Status Codes:**
  - `GET` retrieves resources (`/health`, `/api/customers`, `/api/analytics`).
  - `POST` submits data for action/scoring (`/api/predict`).
  - `200 OK`, `404 Not Found`, `422 Unprocessable Entity` (validation failure), `503 Service Unavailable`.
- **Testing:** Functional test cases always document **Test ID, Input, Expected Result, Actual Result, and Pass/Fail Status**, plus traceability to Requirement IDs (`FR-01`..`FR-03`, `NFR-01`..`NFR-02`).

---

## 4. Cloud-Native Development Revision
- **Containerisation (`Dockerfile`):** Packages application code, runtime (`python:3.11-slim`), dependencies (`requirements.txt`), and entrypoint (`uvicorn`) into a portable, reproducible image.
- **12-Factor Configuration & Secrets:** Configuration (`APP_PORT`, `MODEL_PATH`, thresholds) and secrets (`API_AUTH_SECRET`) belong in **environment variables** or a secret manager, never hardcoded in source code or committed to Git.
- **Stateless Services & Horizontal Scaling:** Keeping the FastAPI/ML inference tier stateless lets orchestrators scale multiple container replicas behind a load balancer while externalising state to persistent databases/volumes.
- **Persistent Volumes:** Databases (`retention.db`) and updated model artefacts should reside on external/mounted storage so container restarts do not erase prediction audit logs.
- **Observability & Health Probes:**
  - Liveness/Readiness endpoints (`/health`) allow orchestrators (Docker/Kubernetes) to detect degraded instances and route traffic safely.
  - Structured logging + latency/drift tracking support production monitoring.
- **Security Best Practices:** Non-root container user (`USER appuser`), minimal base image (`slim`), `.dockerignore` excluding `.env` and `.venv`, and input validation via Pydantic.
