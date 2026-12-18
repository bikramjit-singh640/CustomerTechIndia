import React, { useRef } from "react";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

export function BatchScoringScreen() {
  const { model, intents } = useMvi();
  const fileRef = useRef(null);
  const { data, error } = model.batch;

  const exportCsv = () => {
    if (!data) return;
    const headers = [
      "Customer_ID",
      "Customer_Segment",
      "Region",
      "Monthly_Spend_INR",
      "churn_probability_pct",
      "risk_tier",
      "primary_driver",
      "top_action",
    ];
    const lines = [headers.join(",")].concat(
      data.results.map((r) => headers.map((h) => `"${String(r[h]).replace(/"/g, '""')}"`).join(","))
    );
    const blob = new Blob([lines.join("\n")], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "customertech_batch_predictions.csv";
    link.click();
    URL.revokeObjectURL(url);
    intents.pushToast("Exported scored batch CSV");
  };

  return (
    <div className="card">
      <div className="card-head">
        <div>
          <div className="card-title">Batch Churn Scoring Studio</div>
          <div className="card-sub">Vectorised inference across up to 500 Data Dictionary records via CSV or SQLite</div>
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button className="btn" onClick={intents.runSampleBatch}>Score Sample 25 Accounts</button>
          <button className="btn btn-outline" disabled={!data} onClick={exportCsv}>
            Download Scored CSV
          </button>
        </div>
      </div>

      <div className="filter-bar">
        <input ref={fileRef} type="file" accept=".csv" />
        <button
          className="btn btn-outline"
          onClick={() => {
            const file = fileRef.current?.files?.[0];
            if (file) intents.uploadBatchCsv(file);
            else intents.pushToast("Select a .csv file first");
          }}
        >
          Upload &amp; Score CSV
        </button>
      </div>

      {error && (
        <div style={{ marginBottom: 12 }}>
          <StatusPill variant="High">Batch Error</StatusPill>{" "}
          <span className="card-sub">{error}</span>
        </div>
      )}

      {data && (
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 14 }}>
          <StatusPill variant="Info">Total Scored: {data.total_scored}</StatusPill>
          <StatusPill variant="High">High Risk: {data.summary.high_risk}</StatusPill>
          <StatusPill variant="Medium">Medium Risk: {data.summary.medium_risk}</StatusPill>
          <StatusPill variant="Low">Low Risk: {data.summary.low_risk}</StatusPill>
        </div>
      )}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Customer_ID</th>
              <th>Segment / Region</th>
              <th>Spend INR</th>
              <th>Churn Prob</th>
              <th>Risk Tier</th>
              <th className="wrap-cell">Primary Signal</th>
              <th className="wrap-cell">Recommended Action</th>
            </tr>
          </thead>
          <tbody>
            {!data ? (
              <tr>
                <td colSpan={7}>Click "Score Sample 25 Accounts" or upload a CSV file to run vectorised scoring.</td>
              </tr>
            ) : (
              data.results.map((r) => (
                <tr key={r.Customer_ID}>
                  <td className="nowrap"><strong>{r.Customer_ID}</strong></td>
                  <td>{r.Customer_Segment} / {r.Region}</td>
                  <td className="nowrap">₹{r.Monthly_Spend_INR.toFixed(0)}</td>
                  <td className="nowrap"><strong>{r.churn_probability_pct}%</strong></td>
                  <td className="nowrap"><StatusPill variant={r.risk_tier}>{r.risk_tier}</StatusPill></td>
                  <td className="wrap-cell">{r.primary_driver}</td>
                  <td className="wrap-cell">{r.top_action}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
