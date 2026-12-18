import React from "react";

export function KpiCard({ label, value, note }) {
  return (
    <div className="card kpi-card">
      <div className="kpi-label">{label}</div>
      <div className="kpi-val">{value}</div>
      <div className="kpi-note">{note}</div>
    </div>
  );
}
