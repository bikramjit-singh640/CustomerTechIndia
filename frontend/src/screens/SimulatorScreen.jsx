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
        customer_id: "PRESET-HIGH",
        contract_type: "Month-to-Month",
        subscription_tier: "Basic",
        payment_method: "Manual Invoice",
        auto_renewal: "No",
        region: "North",
        age_group: "26-35",
        tenure_months: 2,
        monthly_charges_inr: 650,
        support_tickets_90d: 5,
        avg_weekly_logins: 1.2,
        days_since_last_login: 38,
      });
    } else {
      intents.replaceSimForm({
        customer_id: "PRESET-LOYAL",
        contract_type: "Two Year",
        subscription_tier: "Premium",
        payment_method: "Auto-Debit Card",
        auto_renewal: "Yes",
        region: "South",
        age_group: "36-50",
        tenure_months: 48,
        monthly_charges_inr: 2450,
        support_tickets_90d: 0,
        avg_weekly_logins: 14.5,
        days_since_last_login: 1,
      });
    }
  };

  const handleLoadSelect = (customerId) => {
    const match = sampleProfiles.find((c) => c.customer_id === customerId);
    if (match) {
      intents.replaceSimForm({
        customer_id: match.customer_id,
        contract_type: match.contract_type,
        subscription_tier: match.subscription_tier,
        payment_method: match.payment_method,
        auto_renewal: match.auto_renewal,
        region: match.region,
        age_group: match.age_group,
        tenure_months: match.tenure_months,
        monthly_charges_inr: match.monthly_charges_inr,
        support_tickets_90d: match.support_tickets_90d,
        avg_weekly_logins: match.avg_weekly_logins ?? 5.0,
        days_since_last_login: match.days_since_last_login,
      });
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    intents.submitPrediction({
      ...form,
      tenure_months: Number(form.tenure_months),
      monthly_charges_inr: Number(form.monthly_charges_inr),
      support_tickets_90d: Number(form.support_tickets_90d),
      avg_weekly_logins: Number(form.avg_weekly_logins),
      days_since_last_login: Number(form.days_since_last_login),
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
            <div className="card-sub">Submit any customer profile to score real-time churn probability</div>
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
              <option key={c.customer_id} value={c.customer_id}>
                {c.customer_id} — {c.contract_type} | {c.subscription_tier} | {c.tenure_months}m
              </option>
            ))}
          </select>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="field">
              <label>Customer ID</label>
              <input value={form.customer_id} onChange={(e) => intents.setSimField("customer_id", e.target.value)} />
            </div>
            <div className="field">
              <label>Contract Type</label>
              <select value={form.contract_type} onChange={(e) => intents.setSimField("contract_type", e.target.value)}>
                <option>Month-to-Month</option><option>One Year</option><option>Two Year</option>
              </select>
            </div>
            <div className="field">
              <label>Subscription Tier</label>
              <select value={form.subscription_tier} onChange={(e) => intents.setSimField("subscription_tier", e.target.value)}>
                <option>Basic</option><option>Standard</option><option>Premium</option>
              </select>
            </div>
            <div className="field">
              <label>Payment Method</label>
              <select value={form.payment_method} onChange={(e) => intents.setSimField("payment_method", e.target.value)}>
                <option>UPI</option><option>Auto-Debit Card</option><option>Net Banking</option><option>Manual Invoice</option>
              </select>
            </div>
            <div className="field">
              <label>Auto Renewal</label>
              <select value={form.auto_renewal} onChange={(e) => intents.setSimField("auto_renewal", e.target.value)}>
                <option>No</option><option>Yes</option>
              </select>
            </div>
            <div className="field">
              <label>Region</label>
              <select value={form.region} onChange={(e) => intents.setSimField("region", e.target.value)}>
                <option>North</option><option>South</option><option>West</option><option>East</option>
              </select>
            </div>
            <div className="field">
              <label>Age Group</label>
              <select value={form.age_group} onChange={(e) => intents.setSimField("age_group", e.target.value)}>
                <option>18-25</option><option>26-35</option><option>36-50</option><option>51+</option>
              </select>
            </div>
            <div className="field">
              <label>Tenure (Months)</label>
              <input type="number" min="0" max="120" value={form.tenure_months} onChange={(e) => intents.setSimField("tenure_months", e.target.value)} required />
            </div>
            <div className="field">
              <label>Monthly Charges (INR)</label>
              <input type="number" step="0.01" min="1" value={form.monthly_charges_inr} onChange={(e) => intents.setSimField("monthly_charges_inr", e.target.value)} required />
            </div>
            <div className="field">
              <label>Support Tickets (90d)</label>
              <input type="number" min="0" max="50" value={form.support_tickets_90d} onChange={(e) => intents.setSimField("support_tickets_90d", e.target.value)} required />
            </div>
            <div className="field">
              <label>Avg Weekly Logins</label>
              <input type="number" step="0.1" min="0" max="100" value={form.avg_weekly_logins} onChange={(e) => intents.setSimField("avg_weekly_logins", e.target.value)} required />
            </div>
            <div className="field">
              <label>Days Since Last Login</label>
              <input type="number" min="0" max="365" value={form.days_since_last_login} onChange={(e) => intents.setSimField("days_since_last_login", e.target.value)} required />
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
                <div style={{ fontSize: "1.1rem", fontWeight: 800 }}>{result.customer_id}</div>
                <div style={{ margin: "5px 0" }}>
                  <StatusPill variant={result.risk_tier}>{result.risk_tier} Risk</StatusPill>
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
                  customer_id: result.customer_id,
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
