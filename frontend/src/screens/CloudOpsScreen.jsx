import React from "react";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

export function CloudOpsScreen() {
  const { model, intents } = useMvi();
  const ops = model.ops.status;
  const predictions = model.ops.predictions;

  if (!ops) return <div className="card">Loading Cloud-Native runtime telemetry...</div>;

  const { config, health, db_counts, container_files, test_report } = ops;

  return (
    <div>
      <div className="grid-2">
        <div className="card">
          <div className="card-head">
            <div>
              <div className="card-title">Cloud-Native Runtime Configuration (Activity 10)</div>
              <div className="card-sub">Environment settings, masked secrets &amp; container readiness</div>
            </div>
            <button className="btn btn-outline btn-sm" onClick={intents.refreshOps}>Refresh</button>
          </div>
          <div className="table-wrap">
            <table>
              <tbody>
                <tr><th>Environment</th><td><StatusPill variant="Info">{config.app_env}</StatusPill> (Port {config.app_port})</td></tr>
                <tr><th>Model Artefact</th><td><code>{config.model_path}</code> (Loaded: {String(health.model_loaded)})</td></tr>
                <tr><th>SQLite Storage</th><td><code>{config.db_path}</code> ({db_counts.customers} users, {db_counts.prediction_logs} logs, {db_counts.retention_campaigns} campaigns)</td></tr>
                <tr><th>Risk Thresholds</th><td>High ≥ {config.high_risk_threshold} | Medium ≥ {config.medium_risk_threshold}</td></tr>
                <tr><th>Secret Injection</th><td><code>API_AUTH_SECRET</code> = <strong>{config.api_auth_secret}</strong></td></tr>
                <tr><th>Container Files</th><td>Dockerfile ({String(container_files.dockerfile)}), Compose ({String(container_files.docker_compose)}), render.yaml ({String(container_files.render_yaml)}), .env.example ({String(container_files.env_example)})</td></tr>
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <div className="card-head">
            <div>
              <div className="card-title">Recent Prediction Audit Log (SQLite)</div>
              <div className="card-sub">Real-time history persisted by POST /api/predict</div>
            </div>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>ID</th><th>Customer_ID</th><th>Segment / Region</th><th>Prob</th><th>Risk</th></tr>
              </thead>
              <tbody>
                {predictions.map((p) => (
                  <tr key={p.id}>
                    <td className="nowrap">#{p.id}</td>
                    <td className="nowrap"><strong>{p.Customer_ID}</strong></td>
                    <td>{p.Customer_Segment} / {p.Region}</td>
                    <td className="nowrap">{(p.churn_probability * 100).toFixed(1)}%</td>
                    <td className="nowrap"><StatusPill variant={p.risk_tier}>{p.risk_tier}</StatusPill></td>
                  </tr>
                ))}
                {predictions.length === 0 && <tr><td colSpan={5}>No predictions logged yet.</td></tr>}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Automated Functional Test Suite Evidence (Activity 11)</div>
            <div className="card-sub">Latest pytest execution report from outputs/test_report.txt</div>
          </div>
        </div>
        <pre className="log-box">{test_report}</pre>
      </div>
    </div>
  );
}
