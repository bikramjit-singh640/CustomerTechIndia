import React, { useState } from "react";
import { SegmentBars } from "../components/ui/SegmentBars";
import { useMvi } from "../mvi/store";

const DIMENSIONS = [
  { key: "contract_type", label: "Contract Type" },
  { key: "tenure_band", label: "Tenure Band" },
  { key: "ticket_band", label: "90-Day Support Tickets" },
  { key: "payment_method", label: "Payment Method" },
  { key: "auto_renewal", label: "Auto-Renewal" },
  { key: "subscription_tier", label: "Subscription Tier" },
  { key: "region", label: "Geographic Region" },
];

export function EdaScreen() {
  const { model } = useMvi();
  const [dimension, setDimension] = useState("contract_type");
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
            style={{ width: 230 }}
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
          <div className="card-title">Visualisation 1: Contract &amp; Payment Churn</div>
          <div className="card-sub" style={{ marginBottom: 10 }}>
            Month-to-Month (49.6%) &amp; Manual Invoice (38.3%) lead attrition
          </div>
          <div className="img-frame">
            <img src="/outputs/eda_contract_churn.png" alt="Contract and Payment Churn" />
          </div>
        </div>
        <div className="card">
          <div className="card-title">Visualisation 2: Tenure &amp; Support Tickets</div>
          <div className="card-sub" style={{ marginBottom: 10 }}>
            0–6m tenure (62.6%) &amp; 3+ tickets (51.6%) define critical retention windows
          </div>
          <div className="img-frame">
            <img src="/outputs/eda_engagement_churn.png" alt="Tenure and Ticket Churn" />
          </div>
        </div>
      </div>
    </div>
  );
}
