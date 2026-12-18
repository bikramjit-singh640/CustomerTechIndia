import React from "react";
import { GaugeRing } from "../components/ui/GaugeRing";
import { KpiCard } from "../components/ui/KpiCard";
import { SegmentBars } from "../components/ui/SegmentBars";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

export function OverviewScreen() {
  const { model, intents } = useMvi();
  const eda = model.analytics?.eda;
  const mdl = model.analytics?.model;
  const metrics = mdl?.selected_metrics;

  if (!eda || !metrics) {
    return <div className="card">Loading executive intelligence telemetry...</div>;
  }

  return (
    <div>
      <div className="kpi-grid">
        <KpiCard
          label="Total Customers"
          value={eda.total_customers.toLocaleString("en-IN")}
          note={`${eda.retained_customers.toLocaleString("en-IN")} retained (${eda.retention_rate_pct}%)`}
        />
        <KpiCard
          label="Overall Churn Rate"
          value={`${eda.overall_churn_rate_pct}%`}
          note={`${eda.churned_customers} churned accounts`}
        />
        <KpiCard
          label="Monthly Revenue at Risk"
          value={`₹${Math.round(eda.monthly_revenue_at_risk_inr).toLocaleString("en-IN")}`}
          note={`Avg monthly bill: ₹${eda.avg_monthly_charges_inr}`}
        />
        <KpiCard
          label="Active Classifier"
          value={mdl.selected_model === "LogisticRegression" ? "Logistic Reg." : mdl.selected_model}
          note={`Recall: ${(metrics.recall * 100).toFixed(1)}% · F1: ${(metrics.f1_score * 100).toFixed(1)}% · AUC: ${metrics.roc_auc.toFixed(3)}`}
        />
      </div>

      <div className="grid-asym">
        <div className="card">
          <div className="card-head">
            <div>
              <div className="card-title">High-Risk Segment Concentration</div>
              <div className="card-sub">Contract flexibility and early tenure dominate churn variance</div>
            </div>
            <button className="btn btn-outline btn-sm" onClick={() => intents.navigate("eda")}>
              Explore 7 Dimensions →
            </button>
          </div>
          <div className="card-sub" style={{ fontWeight: 700, marginBottom: 6 }}>CONTRACT TYPE</div>
          <SegmentBars items={eda.segments.contract_type} />
          <div className="card-sub" style={{ fontWeight: 700, margin: "12px 0 6px" }}>TENURE BAND</div>
          <SegmentBars items={eda.segments.tenure_band} />
        </div>

        <div className="card">
          <div className="card-head">
            <div>
              <div className="card-title">Portfolio Churn Split</div>
              <div className="card-sub">Churned vs retained distribution across 1,500 records</div>
            </div>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 20, flexWrap: "wrap" }}>
            <GaugeRing
              percentage={eda.overall_churn_rate_pct}
              label="Churned"
              color="var(--high)"
              size={148}
            />
            <div style={{ display: "flex", flexDirection: "column", gap: 9, fontSize: "0.85rem" }}>
              <div>
                <StatusPill variant="Low">Retained: {eda.retention_rate_pct}%</StatusPill>{" "}
                <span className="card-sub">({eda.retained_customers} users)</span>
              </div>
              <div>
                <StatusPill variant="High">Churned: {eda.overall_churn_rate_pct}%</StatusPill>{" "}
                <span className="card-sub">({eda.churned_customers} users)</span>
              </div>
              <div>
                <div className="card-sub">Annualised Exposure</div>
                <strong style={{ fontSize: "1.08rem" }}>
                  ₹{Math.round(eda.monthly_revenue_at_risk_inr * 12).toLocaleString("en-IN")} / yr
                </strong>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Priority Watchlist — Month-to-Month Churned Accounts</div>
            <div className="card-sub">Inspect full 360° telemetry or simulate retention offers directly</div>
          </div>
          <button className="btn btn-outline btn-sm" onClick={() => intents.navigate("customers")}>
            Browse All 1,500 →
          </button>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Customer ID</th>
                <th>Contract</th>
                <th>Tier</th>
                <th>Tenure</th>
                <th>Monthly INR</th>
                <th>Tickets (90d)</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {model.watchlist.map((c) => (
                <tr key={c.customer_id}>
                  <td><strong>{c.customer_id}</strong></td>
                  <td>{c.contract_type}</td>
                  <td>{c.subscription_tier}</td>
                  <td>{c.tenure_months}m</td>
                  <td>₹{c.monthly_charges_inr.toFixed(0)}</td>
                  <td>{c.support_tickets_90d}</td>
                  <td>
                    <div style={{ display: "flex", gap: 6 }}>
                      <button
                        className="btn btn-outline btn-sm"
                        onClick={() => intents.openCustomerDrawer(c.customer_id)}
                      >
                        360° View
                      </button>
                      <button
                        className="btn btn-sm"
                        onClick={() => intents.loadIntoSimulator(c)}
                      >
                        Simulate
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
