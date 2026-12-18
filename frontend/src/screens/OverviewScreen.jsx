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
          note={`Avg spend: ₹${eda.avg_monthly_spend_inr}`}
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
              <div className="card-title">High-Risk Segment &amp; Tenure Concentration</div>
              <div className="card-sub">Retail segment and early-tenure customers dominate churn exposure</div>
            </div>
            <button className="btn btn-outline btn-sm" onClick={() => intents.navigate("eda")}>
              Explore 7 Dimensions →
            </button>
          </div>
          <div className="card-sub" style={{ fontWeight: 700, marginBottom: 6 }}>CUSTOMER SEGMENT</div>
          <SegmentBars items={eda.segments.customer_segment} />
          <div className="card-sub" style={{ fontWeight: 700, margin: "12px 0 6px" }}>TENURE BAND</div>
          <SegmentBars items={eda.segments.tenure_band} />
        </div>

        <div className="card">
          <div className="card-head">
            <div>
              <div className="card-title">Portfolio Churn Split</div>
              <div className="card-sub">Churned (Yes) vs Retained (No) across 1,500 accounts</div>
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
            <div className="card-title">Priority Watchlist — Retail Churned Accounts</div>
            <div className="card-sub">Inspect full 360° Data Dictionary telemetry or simulate retention offers</div>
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
                <th>Segment</th>
                <th>Region</th>
                <th>Tenure</th>
                <th>Spend INR</th>
                <th>Tickets</th>
                <th>Satisfaction</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {model.watchlist.map((c) => (
                <tr key={c.Customer_ID}>
                  <td className="nowrap"><strong>{c.Customer_ID}</strong></td>
                  <td>{c.Customer_Segment}</td>
                  <td>{c.Region}</td>
                  <td>{c.Tenure_Months}m</td>
                  <td>₹{c.Monthly_Spend_INR.toFixed(0)}</td>
                  <td>{c.Support_Tickets_90D}</td>
                  <td>{c.Satisfaction_Score ?? "N/A"} / 5</td>
                  <td className="nowrap">
                    <div style={{ display: "flex", gap: 6 }}>
                      <button
                        className="btn btn-outline btn-sm"
                        onClick={() => intents.openCustomerDrawer(c.Customer_ID)}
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
