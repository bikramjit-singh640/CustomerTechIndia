import React from "react";
import { useMvi } from "../mvi/store";
import { StatusPill } from "./ui/StatusPill";

export function CustomerDrawer() {
  const { model, intents } = useMvi();
  const c = model.ui.drawerCustomer;
  if (!c) return null;

  return (
    <div className="backdrop" onClick={intents.closeCustomerDrawer}>
      <div className="drawer" onClick={(e) => e.stopPropagation()}>
        <div className="card-head">
          <div>
            <div className="card-title">Customer 360° — {c.customer_id}</div>
            <div className="card-sub">SQLite customer record &amp; engagement profile</div>
          </div>
          <button className="btn btn-outline btn-sm" onClick={intents.closeCustomerDrawer}>
            Close ✕
          </button>
        </div>

        <div className="table-wrap">
          <table>
            <tbody>
              <tr><th>Region</th><td>{c.region}</td></tr>
              <tr><th>Age Group</th><td>{c.age_group}</td></tr>
              <tr><th>Contract Type</th><td>{c.contract_type}</td></tr>
              <tr><th>Subscription Tier</th><td>{c.subscription_tier}</td></tr>
              <tr><th>Tenure</th><td>{c.tenure_months} months</td></tr>
              <tr><th>Payment Method</th><td>{c.payment_method} (Auto-Renew: {c.auto_renewal})</td></tr>
              <tr><th>Monthly Charges</th><td>₹{c.monthly_charges_inr}</td></tr>
              <tr>
                <th>Total Charges</th>
                <td>{c.total_charges_inr ? `₹${c.total_charges_inr}` : "Missing (median imputed)"}</td>
              </tr>
              <tr><th>Support Tickets (90d)</th><td>{c.support_tickets_90d}</td></tr>
              <tr><th>Avg Weekly Logins</th><td>{c.avg_weekly_logins ?? "Missing (median imputed)"}</td></tr>
              <tr><th>Days Since Login</th><td>{c.days_since_last_login} days</td></tr>
              <tr>
                <th>Historical Label</th>
                <td>
                  <StatusPill variant={c.churned === 1 ? "High" : "Low"}>
                    {c.churned === 1 ? "Churned" : "Retained"}
                  </StatusPill>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <button
          className="btn"
          style={{ width: "100%", justifyContent: "center", marginTop: 16 }}
          onClick={() => intents.loadIntoSimulator(c)}
        >
          Open in Churn Risk Simulator →
        </button>
      </div>
    </div>
  );
}
