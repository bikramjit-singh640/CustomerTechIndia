import React, { useState } from "react";
import { SegmentBars } from "../components/ui/SegmentBars";
import { useMvi } from "../mvi/store";

const DIMENSIONS = [
  { key: "customer_segment", label: "Customer_Segment" },
  { key: "satisfaction_band", label: "Satisfaction_Score Band" },
  { key: "tenure_band", label: "Tenure_Months Band" },
  { key: "ticket_band", label: "Support_Tickets_90D Band" },
  { key: "payment_failure_band", label: "Payment_Failures_90D" },
  { key: "region", label: "Region" },
  { key: "age_group", label: "Age_Group" },
];

export function EdaScreen() {
  const { model } = useMvi();
  const [dimension, setDimension] = useState("customer_segment");
  const eda = model.analytics?.eda;

  if (!eda) return <div className="card">Loading EDA summary...</div>;

  return (
    <div>
      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Interactive Segment Churn Explorer (Activity 4)</div>
            <div className="card-sub">Formula: Churn Rate = (Churned Customers / Total Customers) × 100</div>
          </div>
          <select
            value={dimension}
            onChange={(e) => setDimension(e.target.value)}
            style={{ width: 245 }}
          >
            {DIMENSIONS.map((d) => (
              <option key={d.key} value={d.key}>{d.label}</option>
            ))}
          </select>
        </div>
        <SegmentBars items={eda.segments[dimension] || []} />
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card-title">Visualisation 1: Customer Segment &amp; Satisfaction Score</div>
          <div className="card-sub" style={{ marginBottom: 10 }}>
            Retail segment and low Satisfaction_Score (1–2) show steepest churn risk
          </div>
          <div className="img-frame">
            <img src="/outputs/eda_segment_churn.png" alt="Segment and Satisfaction Churn" />
          </div>
        </div>
        <div className="card">
          <div className="card-title">Visualisation 2: Tenure &amp; Support Tickets (90D)</div>
          <div className="card-sub" style={{ marginBottom: 10 }}>
            0–6m early-tenure users &amp; 3+ ticket accounts require immediate outreach
          </div>
          <div className="img-frame">
            <img src="/outputs/eda_engagement_churn.png" alt="Tenure and Ticket Churn" />
          </div>
        </div>
      </div>
    </div>
  );
}
