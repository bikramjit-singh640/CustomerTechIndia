import React, { useState } from "react";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

export function PlaybooksScreen() {
  const { model, intents } = useMvi();
  const [customerId, setCustomerId] = useState("CTI-10008");
  const [playbook, setPlaybook] = useState("15% Loyalty Discount -> 1-Year Upgrade");
  const [riskTier, setRiskTier] = useState("High");
  const [prob, setProb] = useState(0.78);
  const [owner, setOwner] = useState("Retention Pod A");
  const [notes, setNotes] = useState("");

  const handleCreate = async (e) => {
    e.preventDefault();
    await intents.createCampaign({
      customer_id: customerId,
      playbook_title: playbook,
      risk_tier: riskTier,
      churn_probability: Number(prob),
      owner,
      notes,
    });
    setNotes("");
  };

  return (
    <div>
      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Active Retention Campaigns (SQLite)</div>
            <div className="card-sub">Track interventions from Pending → In Progress → Retained</div>
          </div>
          <select
            value={model.campaigns.statusFilter}
            onChange={(e) => intents.filterCampaigns(e.target.value)}
            style={{ width: 165 }}
          >
            <option value="">All Statuses</option>
            <option>Pending</option>
            <option>In Progress</option>
            <option>Retained</option>
            <option>Closed</option>
          </select>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Customer</th>
                <th>Playbook Action</th>
                <th>Risk / Prob</th>
                <th>Owner</th>
                <th>Status</th>
                <th>Update</th>
              </tr>
            </thead>
            <tbody>
              {model.campaigns.items.map((c) => (
                <tr key={c.id}>
                  <td className="nowrap"><strong>{c.customer_id}</strong></td>
                  <td className="wrap-cell">{c.playbook_title}</td>
                  <td className="nowrap">
                    <StatusPill variant={c.risk_tier}>{c.risk_tier}</StatusPill>{" "}
                    <span>({(c.churn_probability * 100).toFixed(1)}%)</span>
                  </td>
                  <td>{c.owner}</td>
                  <td><StatusPill variant="Info">{c.status}</StatusPill></td>
                  <td>
                    <select
                      value={c.status}
                      onChange={(e) => intents.updateCampaignStatus(c.id, e.target.value)}
                      style={{ width: 112, padding: "4px 6px", fontSize: "0.76rem" }}
                    >
                      <option>Pending</option>
                      <option>In Progress</option>
                      <option>Retained</option>
                      <option>Closed</option>
                    </select>
                  </td>
                </tr>
              ))}
              {model.campaigns.items.length === 0 && (
                <tr><td colSpan={6}>No retention campaigns match filter.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Create Retention Task</div>
            <div className="card-sub">Assign a targeted playbook to a Retention Pod</div>
          </div>
        </div>

        <form onSubmit={handleCreate}>
          <div className="field" style={{ marginBottom: 10 }}>
            <label>Customer ID</label>
            <input value={customerId} onChange={(e) => setCustomerId(e.target.value)} required />
          </div>
          <div className="field" style={{ marginBottom: 10 }}>
            <label>Playbook Action</label>
            <select value={playbook} onChange={(e) => setPlaybook(e.target.value)}>
              <option>15% Loyalty Discount -&gt; 1-Year Upgrade</option>
              <option>Tier-2 Specialist 24h Callback</option>
              <option>INR 150 UPI AutoPay Migration Credit</option>
              <option>30-Day Customer Success Onboarding Call</option>
            </select>
          </div>
          <div className="form-grid" style={{ marginBottom: 10 }}>
            <div className="field">
              <label>Risk Tier</label>
              <select value={riskTier} onChange={(e) => setRiskTier(e.target.value)}>
                <option>High</option><option>Medium</option><option>Low</option>
              </select>
            </div>
            <div className="field">
              <label>Probability (0–1)</label>
              <input type="number" step="0.01" min="0" max="1" value={prob} onChange={(e) => setProb(e.target.value)} required />
            </div>
          </div>
          <div className="field" style={{ marginBottom: 10 }}>
            <label>Assigned Owner</label>
            <input value={owner} onChange={(e) => setOwner(e.target.value)} required />
          </div>
          <div className="field" style={{ marginBottom: 12 }}>
            <label>Notes</label>
            <textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Outreach context..." />
          </div>
          <button className="btn" type="submit" style={{ width: "100%", justifyContent: "center" }}>
            Create Retention Campaign
          </button>
        </form>
      </div>
    </div>
  );
}
