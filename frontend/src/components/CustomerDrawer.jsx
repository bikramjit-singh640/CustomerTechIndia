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
            <div className="card-title">Customer 360° — {c.Customer_ID}</div>
            <div className="card-sub">Data Dictionary schema · SQLite record</div>
          </div>
          <button className="btn btn-outline btn-sm" onClick={intents.closeCustomerDrawer}>
            Close ✕
          </button>
        </div>

        <div className="table-wrap">
          <table>
            <tbody>
              <tr><th>Age_Group</th><td>{c.Age_Group}</td></tr>
              <tr><th>Region</th><td>{c.Region}</td></tr>
              <tr><th>Customer_Segment</th><td>{c.Customer_Segment}</td></tr>
              <tr><th>Tenure_Months</th><td>{c.Tenure_Months} months</td></tr>
              <tr><th>Monthly_Spend_INR</th><td>₹{c.Monthly_Spend_INR}</td></tr>
              <tr><th>Transactions_90D</th><td>{c.Transactions_90D}</td></tr>
              <tr><th>Support_Tickets_90D</th><td>{c.Support_Tickets_90D}</td></tr>
              <tr>
                <th>Avg_Response_Hours</th>
                <td>{c.Avg_Response_Hours ?? "Missing (median imputed)"}</td>
              </tr>
              <tr>
                <th>Satisfaction_Score</th>
                <td>{c.Satisfaction_Score ? `${c.Satisfaction_Score} / 5` : "Missing (median imputed)"}</td>
              </tr>
              <tr><th>App_Logins_30D</th><td>{c.App_Logins_30D}</td></tr>
              <tr><th>Days_Since_Last_Purchase</th><td>{c.Days_Since_Last_Purchase} days</td></tr>
              <tr>
                <th>Discount_Usage_Pct</th>
                <td>{c.Discount_Usage_Pct !== null ? `${c.Discount_Usage_Pct}%` : "Missing (median imputed)"}</td>
              </tr>
              <tr><th>Payment_Failures_90D</th><td>{c.Payment_Failures_90D}</td></tr>
              <tr>
                <th>Churned</th>
                <td>
                  <StatusPill variant={c.Churned === "Yes" ? "High" : "Low"}>
                    {c.Churned}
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
