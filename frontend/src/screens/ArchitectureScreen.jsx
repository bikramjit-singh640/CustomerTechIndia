import React from "react";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

const ENDPOINTS = [
  ["GET", "/health", "Liveness & readiness probe"],
  ["GET", "/api/analytics", "EDA KPIs, 7 segments & model metrics"],
  ["GET", "/api/cohorts", "Tenure × Contract churn cohort heatmap"],
  ["GET", "/api/customers", "Filtered & paginated SQLite directory"],
  ["POST", "/api/predict", "Single customer prediction & audit log"],
  ["POST", "/api/predict-batch", "Vectorised JSON / CSV batch scoring"],
  ["CRUD", "/api/campaigns", "Retention playbook workflow management"],
  ["GET", "/api/ops-status", "Masked config, container checks & pytest report"],
];

export function ArchitectureScreen() {
  const { model } = useMvi();
  const eda = model.analytics?.eda;

  return (
    <div>
      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">3-Tier Software &amp; Cloud-Native Architecture (Activity 8)</div>
            <div className="card-sub">React MVI UI ↔ FastAPI Validation &amp; ML Service ↔ SQLite &amp; Joblib Storage</div>
          </div>
          <StatusPill variant="Info">Clean MVI + REST Separation</StatusPill>
        </div>
        <div className="img-frame">
          <img src="/docs-assets/architecture_diagram.png" alt="Architecture Diagram" />
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card-title" style={{ marginBottom: 10 }}>Dataset Quality &amp; Leakage Audit (Activities 3 &amp; 5)</div>
          {!eda ? (
            <div className="card-sub">Loading dataset profile...</div>
          ) : (
            <ul className="clean-list">
              <li>Total Rows: <strong>{eda.total_customers}</strong> | Duplicates: <strong>{eda.duplicate_rows}</strong></li>
              <li>Class Balance: <strong>{eda.churned_customers} Churned ({eda.overall_churn_rate_pct}%)</strong> vs <strong>{eda.retained_customers} Retained ({eda.retention_rate_pct}%)</strong></li>
              {Object.entries(eda.missing_values).map(([col, cnt]) => (
                <li key={col}>
                  <code>{col}</code>: <strong>{cnt}</strong> missing ({((cnt / eda.total_customers) * 100).toFixed(2)}%) → Median imputed
                </li>
              ))}
              <li>Excluded Field (Identifier Protection): <code>Customer_ID</code> dropped prior to modelling</li>
              <li>Target Mapping: <code>Churned</code> (<code>Yes</code>/<code>No</code> → <code>1</code>/<code>0</code>)</li>
              <li>Train/Test Preprocessing: 80/20 Stratified split BEFORE fitting <code>ColumnTransformer</code></li>
            </ul>
          )}
        </div>

        <div className="card">
          <div className="card-title" style={{ marginBottom: 10 }}>REST API Boundary Catalog</div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Method</th><th>Endpoint</th><th>Purpose</th></tr>
              </thead>
              <tbody>
                {ENDPOINTS.map(([method, path, desc]) => (
                  <tr key={path}>
                    <td><StatusPill variant={method === "POST" ? "Low" : method === "CRUD" ? "Medium" : "Info"}>{method}</StatusPill></td>
                    <td><code>{path}</code></td>
                    <td className="wrap-cell">{desc}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
