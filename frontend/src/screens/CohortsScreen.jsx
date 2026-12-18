import React, { useState } from "react";
import { useMvi } from "../mvi/store";

const TENURES = ["0-6m", "7-12m", "13-24m", "25m+"];
const SEGMENTS = ["Retail", "SMB", "Enterprise"];

export function CohortsScreen() {
  const { model } = useMvi();
  const [segmentImprove, setSegmentImprove] = useState(20);
  const [ticketReduce, setTicketReduce] = useState(25);
  const cohorts = model.cohorts;

  if (!cohorts) return <div className="card">Loading cohort matrix...</div>;

  const lookup = {};
  cohorts.cohort_matrix.forEach((r) => {
    lookup[`${r.tenure_band}|${r.customer_segment}`] = r;
  });

  const retail = cohorts.customer_segments.find((x) => x.segment === "Retail");
  const smb = cohorts.customer_segments.find((x) => x.segment === "SMB");
  const tkt3 = cohorts.ticket_segments.find((x) => x.segment === "3+ Tickets");

  const converted = Math.round(retail.total_customers * (segmentImprove / 100));
  const savedSeg = converted * Math.max(0, (retail.churn_rate_pct - smb.churn_rate_pct) / 100);
  const savedTickets = tkt3.churned_customers * (ticketReduce / 100) * 0.45;
  const totalSaved = Math.round(savedSeg + savedTickets);
  const projectedChurn = Math.max(
    0,
    ((cohorts.churned_customers - totalSaved) / cohorts.total_customers) * 100
  );
  const monthlyProtected = Math.round(totalSaved * cohorts.avg_monthly_spend_inr);

  return (
    <div className="grid-asym">
      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Tenure × Customer_Segment Churn Cohort Heatmap</div>
            <div className="card-sub">Cross-sectional churn density across commercial tiers and lifecycle stages</div>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Tenure Band</th>
                {SEGMENTS.map((s) => <th key={s}>{s}</th>)}
              </tr>
            </thead>
            <tbody>
              {TENURES.map((t) => (
                <tr key={t}>
                  <td><strong>{t}</strong></td>
                  {SEGMENTS.map((s) => {
                    const cell = lookup[`${t}|${s}`];
                    if (!cell || cell.total_customers === 0) {
                      return (
                        <td key={s}>
                          <div className="heatmap-cell" style={{ background: "var(--surface-alt)", color: "var(--muted)" }}>
                            No Accounts
                          </div>
                        </td>
                      );
                    }
                    const rate = cell.churn_rate_pct;
                    const bg = rate >= 45 ? "var(--high-bg)" : rate >= 25 ? "var(--medium-bg)" : "var(--low-bg)";
                    const fg = rate >= 45 ? "var(--high)" : rate >= 25 ? "var(--medium)" : "var(--low)";
                    return (
                      <td key={s}>
                        <div className="heatmap-cell" style={{ background: bg, color: fg }}>
                          {rate}% Churn
                          <div style={{ fontWeight: 500, fontSize: "0.73rem" }}>
                            {cell.churned_customers}/{cell.total_customers} users
                          </div>
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Retention ROI &amp; Revenue Impact Simulator</div>
            <div className="card-sub">Model financial upside from targeted CustomerTech interventions</div>
          </div>
        </div>

        <div className="field" style={{ marginBottom: 14 }}>
          <label>Retail → SMB Loyalty Plan Upgrade: <strong>{segmentImprove}%</strong></label>
          <input
            type="range"
            min="0"
            max="60"
            value={segmentImprove}
            onChange={(e) => setSegmentImprove(Number(e.target.value))}
            style={{ padding: 0, border: "none" }}
          />
        </div>

        <div className="field" style={{ marginBottom: 16 }}>
          <label>3+ Ticket Churn Reduction (4h SLA): <strong>{ticketReduce}%</strong></label>
          <input
            type="range"
            min="0"
            max="60"
            value={ticketReduce}
            onChange={(e) => setTicketReduce(Number(e.target.value))}
            style={{ padding: 0, border: "none" }}
          />
        </div>

        <div style={{ background: "var(--surface-alt)", border: "1px solid var(--border)", borderRadius: 10, padding: 16 }}>
          <div className="card-sub" style={{ marginBottom: 6 }}>Projected Portfolio Impact (1,500 Customers)</div>
          <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--low)", marginBottom: 8 }}>
            {totalSaved} Customers Saved / Cycle
          </div>
          <ul className="clean-list">
            <li>Projected Churn Rate: <strong>{cohorts.overall_churn_rate_pct}% → {projectedChurn.toFixed(2)}%</strong></li>
            <li>Monthly Revenue Protected: <strong>₹{monthlyProtected.toLocaleString("en-IN")}</strong></li>
            <li>Annualised Revenue Impact: <strong>₹{(monthlyProtected * 12).toLocaleString("en-IN")} / yr</strong></li>
          </ul>
        </div>
      </div>
    </div>
  );
}
