import React from "react";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

export function CustomersScreen() {
  const { model, intents } = useMvi();
  const { rows, totalMatching, offset, limit, filters } = model.directory;
  const start = totalMatching === 0 ? 0 : offset + 1;
  const end = offset + rows.length;

  return (
    <div className="card">
      <div className="card-head">
        <div>
          <div className="card-title">Customer Intelligence Directory (SQLite)</div>
          <div className="card-sub">{totalMatching.toLocaleString("en-IN")} matching accounts</div>
        </div>
      </div>

      <div className="filter-bar">
        <input
          value={filters.search}
          onChange={(e) => intents.updateDirectoryFilter({ search: e.target.value })}
          placeholder="Search Customer ID (CTI-10025) or payment..."
        />
        <select
          value={filters.contract_type}
          onChange={(e) => intents.updateDirectoryFilter({ contract_type: e.target.value })}
        >
          <option value="">All Contracts</option>
          <option>Month-to-Month</option>
          <option>One Year</option>
          <option>Two Year</option>
        </select>
        <select
          value={filters.subscription_tier}
          onChange={(e) => intents.updateDirectoryFilter({ subscription_tier: e.target.value })}
        >
          <option value="">All Tiers</option>
          <option>Basic</option>
          <option>Standard</option>
          <option>Premium</option>
        </select>
        <select
          value={filters.region}
          onChange={(e) => intents.updateDirectoryFilter({ region: e.target.value })}
        >
          <option value="">All Regions</option>
          <option>North</option>
          <option>South</option>
          <option>West</option>
          <option>East</option>
        </select>
        <select
          value={filters.churned}
          onChange={(e) => intents.updateDirectoryFilter({ churned: e.target.value })}
        >
          <option value="">All Status</option>
          <option value="1">Churned (1)</option>
          <option value="0">Retained (0)</option>
        </select>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Region</th>
              <th>Tier</th>
              <th>Contract</th>
              <th>Tenure</th>
              <th>Payment</th>
              <th>Monthly INR</th>
              <th>Tickets</th>
              <th>Logins/wk</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((c) => (
              <tr key={c.customer_id}>
                <td><strong>{c.customer_id}</strong></td>
                <td>{c.region}</td>
                <td>{c.subscription_tier}</td>
                <td>{c.contract_type}</td>
                <td>{c.tenure_months}m</td>
                <td>{c.payment_method}</td>
                <td>₹{c.monthly_charges_inr.toFixed(0)}</td>
                <td>{c.support_tickets_90d}</td>
                <td>{c.avg_weekly_logins ?? "N/A"}</td>
                <td>
                  <StatusPill variant={c.churned === 1 ? "High" : "Low"}>
                    {c.churned === 1 ? "Churned" : "Retained"}
                  </StatusPill>
                </td>
                <td>
                  <div style={{ display: "flex", gap: 6 }}>
                    <button
                      className="btn btn-outline btn-sm"
                      onClick={() => intents.openCustomerDrawer(c.customer_id)}
                    >
                      360° View
                    </button>
                    <button className="btn btn-sm" onClick={() => intents.loadIntoSimulator(c)}>
                      Score
                    </button>
                  </div>
                </td>
              </tr>
            ))}
            {rows.length === 0 && (
              <tr>
                <td colSpan={11}>No matching customer accounts found.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 14 }}>
        <span className="card-sub">
          Showing {start}–{end} of {totalMatching}
        </span>
        <div style={{ display: "flex", gap: 8 }}>
          <button
            className="btn btn-outline btn-sm"
            disabled={offset <= 0}
            onClick={() => intents.paginateDirectory(Math.max(0, offset - limit))}
          >
            ← Previous
          </button>
          <button
            className="btn btn-outline btn-sm"
            disabled={offset + limit >= totalMatching}
            onClick={() => intents.paginateDirectory(offset + limit)}
          >
            Next →
          </button>
        </div>
      </div>
    </div>
  );
}
