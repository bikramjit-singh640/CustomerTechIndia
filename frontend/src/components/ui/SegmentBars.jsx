import React from "react";

function getBarColor(rate) {
  if (rate >= 35) return "var(--high)";
  if (rate >= 20) return "var(--medium)";
  return "var(--low)";
}

export function SegmentBars({ items = [] }) {
  return (
    <div>
      {items.map((item) => (
        <div className="bar-row" key={item.segment}>
          <div className="bar-meta">
            <span>
              {item.segment} ({item.churned_customers}/{item.total_customers})
            </span>
            <span>{item.churn_rate_pct}%</span>
          </div>
          <div className="bar-track">
            <div
              className="bar-fill"
              style={{
                width: `${Math.min(item.churn_rate_pct * 1.45, 100)}%`,
                background: getBarColor(item.churn_rate_pct),
              }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}
