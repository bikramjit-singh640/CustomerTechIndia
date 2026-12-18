import React from "react";
import { GaugeRing } from "../components/ui/GaugeRing";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

export function SimulatorScreen() {
  const { model, intents } = useMvi();
  const { form, result, error, sampleProfiles } = model.simulator;

  const applyPreset = (kind) => {
    if (kind === "high") {
      intents.replaceSimForm({
        Customer_ID: "PRESET-HIGH",
        Age_Group: "26-35",
        Region: "North",
        Customer_Segment: "Retail",
        Tenure_Months: 2,
        Monthly_Spend_INR: 750,
        Transactions_90D: 1,
        Support_Tickets_90D: 5,
        Avg_Response_Hours: 36.0,
        Satisfaction_Score: 1,
        App_Logins_30D: 2,
        Days_Since_Last_Purchase: 48,
        Discount_Usage_Pct: 55,
        Payment_Failures_90D: 3,
      });
    } else {
      intents.replaceSimForm({
        Customer_ID: "PRESET-LOYAL",
        Age_Group: "36-50",
        Region: "South",
        Customer_Segment: "Enterprise",
        Tenure_Months: 48,
        Monthly_Spend_INR: 7200,
        Transactions_90D: 22,
        Support_Tickets_90D: 0,
        Avg_Response_Hours: 4.5,
        Satisfaction_Score: 5,
        App_Logins_30D: 38,
        Days_Since_Last_Purchase: 3,
        Discount_Usage_Pct: 8,
        Payment_Failures_90D: 0,
      });
    }
  };

  const handleLoadSelect = (customerId) => {
    const match = sampleProfiles.find((c) => c.Customer_ID === customerId);
    if (match) intents.loadIntoSimulator(match);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    intents.submitPrediction({
      ...form,
      Tenure_Months: Number(form.Tenure_Months),
      Monthly_Spend_INR: Number(form.Monthly_Spend_INR),
      Transactions_90D: Number(form.Transactions_90D),
      Support_Tickets_90D: Number(form.Support_Tickets_90D),
      Avg_Response_Hours: Number(form.Avg_Response_Hours),
      Satisfaction_Score: Number(form.Satisfaction_Score),
      App_Logins_30D: Number(form.App_Logins_30D),
      Days_Since_Last_Purchase: Number(form.Days_Since_Last_Purchase),
      Discount_Usage_Pct: Number(form.Discount_Usage_Pct),
      Payment_Failures_90D: Number(form.Payment_Failures_90D),
    });
  };

  const tierColor =
    result?.risk_tier === "High"
      ? "var(--high)"
      : result?.risk_tier === "Medium"
      ? "var(--medium)"
      : "var(--low)";

  return (
    <div className="grid-2">
      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Customer Profile &amp; Risk Simulator</div>
            <div className="card-sub">14 Data Dictionary predictor fields · Live ML inference</div>
          </div>
          <div style={{ display: "flex", gap: 6 }}>
            <button className="btn btn-outline btn-sm" type="button" onClick={() => applyPreset("high")}>
              High-Risk Preset
            </button>
            <button className="btn btn-outline btn-sm" type="button" onClick={() => applyPreset("low")}>
              Loyal Preset
            </button>
          </div>
        </div>

        <div className="filter-bar">
          <select defaultValue="" onChange={(e) => handleLoadSelect(e.target.value)}>
            <option value="">-- Quick Load SQLite Account --</option>
            {sampleProfiles.map((c) => (
              <option key={c.Customer_ID} value={c.Customer_ID}>
                {c.Customer_ID} — {c.Customer_Segment} | {c.Region} | {c.Tenure_Months}m
              </option>
            ))}
          </select>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="field">
              <label>Customer_ID</label>
              <input value={form.Customer_ID} onChange={(e) => intents.setSimField("Customer_ID", e.target.value)} />
            </div>
            <div className="field">
              <label>Customer_Segment</label>
              <select value={form.Customer_Segment} onChange={(e) => intents.setSimField("Customer_Segment", e.target.value)}>
                <option>Retail</option><option>SMB</option><option>Enterprise</option>
              </select>
            </div>
            <div className="field">
              <label>Region</label>
              <select value={form.Region} onChange={(e) => intents.setSimField("Region", e.target.value)}>
                <option>North</option><option>South</option><option>West</option><option>East</option>
              </select>
            </div>
            <div className="field">
              <label>Age_Group</label>
              <select value={form.Age_Group} onChange={(e) => intents.setSimField("Age_Group", e.target.value)}>
                <option>18-25</option><option>26-35</option><option>36-50</option><option>51+</option>
              </select>
            </div>
            <div className="field">
              <label>Tenure_Months</label>
              <input type="number" min="0" max="120" value={form.Tenure_Months} onChange={(e) => intents.setSimField("Tenure_Months", e.target.value)} required />
            </div>
            <div className="field">
              <label>Monthly_Spend_INR</label>
              <input type="number" step="0.01" min="1" value={form.Monthly_Spend_INR} onChange={(e) => intents.setSimField("Monthly_Spend_INR", e.target.value)} required />
            </div>
            <div className="field">
              <label>Transactions_90D</label>
              <input type="number" min="0" max="500" value={form.Transactions_90D} onChange={(e) => intents.setSimField("Transactions_90D", e.target.value)} required />
            </div>
            <div className="field">
              <label>Support_Tickets_90D</label>
              <input type="number" min="0" max="100" value={form.Support_Tickets_90D} onChange={(e) => intents.setSimField("Support_Tickets_90D", e.target.value)} required />
            </div>
            <div className="field">
              <label>Avg_Response_Hours</label>
              <input type="number" step="0.1" min="0" max="240" value={form.Avg_Response_Hours} onChange={(e) => intents.setSimField("Avg_Response_Hours", e.target.value)} required />
            </div>
            <div className="field">
              <label>Satisfaction_Score (1–5)</label>
              <input type="number" min="1" max="5" step="1" value={form.Satisfaction_Score} onChange={(e) => intents.setSimField("Satisfaction_Score", e.target.value)} required />
            </div>
            <div className="field">
              <label>App_Logins_30D</label>
              <input type="number" min="0" max="500" value={form.App_Logins_30D} onChange={(e) => intents.setSimField("App_Logins_30D", e.target.value)} required />
            </div>
            <div className="field">
              <label>Days_Since_Last_Purchase</label>
              <input type="number" min="0" max="365" value={form.Days_Since_Last_Purchase} onChange={(e) => intents.setSimField("Days_Since_Last_Purchase", e.target.value)} required />
            </div>
            <div className="field">
              <label>Discount_Usage_Pct (%)</label>
              <input type="number" step="0.1" min="0" max="100" value={form.Discount_Usage_Pct} onChange={(e) => intents.setSimField("Discount_Usage_Pct", e.target.value)} required />
            </div>
            <div className="field">
              <label>Payment_Failures_90D</label>
              <input type="number" min="0" max="50" value={form.Payment_Failures_90D} onChange={(e) => intents.setSimField("Payment_Failures_90D", e.target.value)} required />
            </div>
          </div>

          <button className="btn" type="submit" style={{ width: "100%", justifyContent: "center", marginTop: 14 }}>
            Predict Churn Risk &amp; Recommend Action
          </button>
        </form>
      </div>

      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Live Scoring Result &amp; Retention Playbook</div>
            <div className="card-sub">Probability ring, key risk drivers, and SQLite audit logging</div>
          </div>
        </div>

        {error && (
          <div style={{ marginBottom: 12 }}>
            <StatusPill variant="High">Validation Error</StatusPill>{" "}
            <span className="card-sub">{error}</span>
          </div>
        )}

        {!result ? (
          <div style={{ background: "var(--surface-alt)", border: "1px solid var(--border)", borderRadius: 10, padding: 18 }}>
            Submit a customer profile on the left to inspect churn probability, risk drivers, and tailored retention actions.
          </div>
        ) : (
          <div style={{ background: "var(--surface-alt)", border: "1px solid var(--border)", borderRadius: 10, padding: 18 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 18, flexWrap: "wrap", marginBottom: 14 }}>
              <GaugeRing percentage={result.churn_probability_pct} label="Churn Prob" color={tierColor} size={126} />
              <div>
                <div style={{ fontSize: "1.1rem", fontWeight: 800 }}>{result.Customer_ID}</div>
                <div style={{ margin: "5px 0" }}>
                  <StatusPill variant={result.risk_tier}>{result.risk_tier} Risk</StatusPill>{" "}
                  <StatusPill variant="Info">Predicted: {result.predicted_churn}</StatusPill>
                </div>
                <div className="card-sub">Model: {result.model_name} · Audit Log #{result.log_id}</div>
              </div>
            </div>

            <div style={{ fontSize: "0.84rem", fontWeight: 700 }}>Key Risk Signals:</div>
            <ul className="clean-list">
              {result.risk_drivers.map((d) => <li key={d}>{d}</li>)}
            </ul>

            <div style={{ fontSize: "0.84rem", fontWeight: 700, marginTop: 12 }}>Recommended Retention Actions:</div>
            <ul className="clean-list">
              {result.recommended_actions.map((a) => <li key={a}>{a}</li>)}
            </ul>

            <button
              className="btn btn-emerald"
              type="button"
              style={{ marginTop: 14 }}
              onClick={() =>
                intents.createCampaign({
                  customer_id: result.Customer_ID,
                  playbook_title: result.recommended_actions[0],
                  risk_tier: result.risk_tier,
                  churn_probability: result.churn_probability,
                  owner: "Retention Pod A",
                  notes: result.risk_drivers.join("; "),
                })
              }
            >
              + Assign Top Action to Retention Playbooks
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
