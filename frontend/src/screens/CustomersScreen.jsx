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
          <div className="card-sub">{totalMatching.toLocaleString("en-IN")} matching accounts · 15-Column Data Dictionary</div>
        </div>
      </div>

      <div className="filter-bar">
        <input
          value={filters.search}
          onChange={(e) => intents.updateDirectoryFilter({ search: e.target.value })}
          placeholder="Search Customer_ID (CTI-10025) or segment..."
        />
        <select
          value={filters.customer_segment}
          onChange={(e) => intents.updateDirectoryFilter({ customer_segment: e.target.value })}
        >
          <option value="">All Segments</option>
          <option>Retail</option>
          <option>SMB</option>
          <option>Enterprise</option>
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
          value={filters.age_group}
          onChange={(e) => intents.updateDirectoryFilter({ age_group: e.target.value })}
        >
          <option value="">All Age Groups</option>
          <option>18-25</option>
          <option>26-35</option>
          <option>36-50</option>
          <option>51+</option>
        </select>
        <select
          value={filters.churned}
          onChange={(e) => intents.updateDirectoryFilter({ churned: e.target.value })}
        >
          <option value="">All Status</option>
          <option value="Yes">Churned (Yes)</option>
          <option value="No">Retained (No)</option>
        </select>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Customer_ID</th>
              <th>Segment</th>
              <th>Region</th>
              <th>Tenure</th>
              <th>Spend INR</th>
              <th>Tickets</th>
              <th>Sat.</th>
              <th>Logins/30d</th>
              <th>Pay Fail</th>
              <th>Churned</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((c) => (
              <tr key={c.Customer_ID}>
                <td className="nowrap"><strong>{c.Customer_ID}</strong></td>
                <td>{c.Customer_Segment}</td>
                <td>{c.Region}</td>
                <td>{c.Tenure_Months}m</td>
                <td>₹{c.Monthly_Spend_INR.toFixed(0)}</td>
                <td>{c.Support_Tickets_90D}</td>
                <td>{c.Satisfaction_Score ?? "N/A"}</td>
                <td>{c.App_Logins_30D}</td>
                <td>{c.Payment_Failures_90D}</td>
                <td>
                  <StatusPill variant={c.Churned === "Yes" ? "High" : "Low"}>
                    {c.Churned}
                  </StatusPill>
                </td>
                <td className="nowrap">
                  <div style={{ display: "flex", gap: 6 }}>
                    <button
                      className="btn btn-outline btn-sm"
                      onClick={() => intents.openCustomerDrawer(c.Customer_ID)}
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
