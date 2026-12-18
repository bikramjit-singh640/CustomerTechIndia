"""Activity 3 & 4: Dataset profiling, KPI calculation, cohort matrix, and visualisations."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.config import settings


def compute_segment_churn(df: pd.DataFrame, group_col: str) -> list[dict]:
    """Compute customer count, churned count, and churn rate (%) per segment."""
    grouped = (
        df.groupby(group_col, observed=False)["_churn_bin"]
        .agg(total_customers="count", churned_customers="sum")
        .reset_index()
    )
    grouped["churn_rate_pct"] = (grouped["churned_customers"] / grouped["total_customers"] * 100).round(2)
    records = []
    for _, row in grouped.iterrows():
        records.append(
            {
                "segment": str(row[group_col]),
                "total_customers": int(row["total_customers"]),
                "churned_customers": int(row["churned_customers"]),
                "churn_rate_pct": float(row["churn_rate_pct"]),
            }
        )
    return records


def run_eda(
    data_path: Path | None = None,
    outputs_dir: Path | None = None,
) -> dict:
    """Profile dataset quality, compute churn KPIs, and save 2 business visualisations."""
    src_path = data_path or settings.data_path
    out_dir = outputs_dir or settings.outputs_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(src_path)
    working_df = df.copy()
    working_df["_churn_bin"] = (
        working_df["Churned"].astype(str).str.strip() == "Yes"
    ).astype(int)

    total_customers = int(len(working_df))
    churned_customers = int(working_df["_churn_bin"].sum())
    retained_customers = total_customers - churned_customers
    overall_churn_rate = round(churned_customers / total_customers * 100, 2)
    avg_monthly_spend = round(float(working_df["Monthly_Spend_INR"].mean()), 2)
    monthly_revenue_at_risk = round(
        float(working_df.loc[working_df["_churn_bin"] == 1, "Monthly_Spend_INR"].sum()), 2
    )

    missing_counts = {col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0}
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}

    working_df["tenure_band"] = pd.cut(
        working_df["Tenure_Months"],
        bins=[0, 6, 12, 24, 120],
        labels=["0-6m", "7-12m", "13-24m", "25m+"],
    )
    working_df["ticket_band"] = pd.cut(
        working_df["Support_Tickets_90D"],
        bins=[-1, 0, 2, 50],
        labels=["0 Tickets", "1-2 Tickets", "3+ Tickets"],
    )
    working_df["satisfaction_band"] = pd.cut(
        working_df["Satisfaction_Score"].fillna(-1),
        bins=[-2, 0, 2, 3, 5],
        labels=["Missing", "1-2 (Low)", "3 (Neutral)", "4-5 (High)"],
    )
    working_df["payment_failure_band"] = pd.cut(
        working_df["Payment_Failures_90D"],
        bins=[-1, 0, 1, 20],
        labels=["0 Failures", "1 Failure", "2+ Failures"],
    )

    by_segment = compute_segment_churn(working_df, "Customer_Segment")
    by_tenure = compute_segment_churn(working_df, "tenure_band")
    by_tickets = compute_segment_churn(working_df, "ticket_band")
    by_satisfaction = [
        r for r in compute_segment_churn(working_df, "satisfaction_band") if r["segment"] != "Missing"
    ]
    by_payment_fail = compute_segment_churn(working_df, "payment_failure_band")
    by_region = compute_segment_churn(working_df, "Region")
    by_age_group = compute_segment_churn(working_df, "Age_Group")

    cohort_rows = []
    cohort_grouped = (
        working_df.groupby(["tenure_band", "Customer_Segment"], observed=False)
        .agg(
            total_customers=("_churn_bin", "count"),
            churned_customers=("_churn_bin", "sum"),
            monthly_revenue_inr=("Monthly_Spend_INR", "sum"),
        )
        .reset_index()
    )
    for _, crow in cohort_grouped.iterrows():
        tot = int(crow["total_customers"])
        ch = int(crow["churned_customers"])
        cohort_rows.append(
            {
                "tenure_band": str(crow["tenure_band"]),
                "customer_segment": str(crow["Customer_Segment"]),
                "total_customers": tot,
                "churned_customers": ch,
                "churn_rate_pct": round(ch / tot * 100, 2) if tot else 0.0,
                "monthly_revenue_inr": round(float(crow["monthly_revenue_inr"]), 2),
            }
        )

    # Visualisation 1: Churn Rate by Customer Segment & Satisfaction Score
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    fig.patch.set_facecolor("#ffffff")

    seg_labels = [r["segment"] for r in by_segment]
    seg_rates = [r["churn_rate_pct"] for r in by_segment]
    bars1 = axes[0].bar(seg_labels, seg_rates, color=["#2e7d32", "#f0ad4e", "#d9534f"], width=0.55)
    axes[0].set_title("Churn Rate by Customer Segment", fontsize=12, fontweight="bold", pad=12)
    axes[0].set_ylabel("Churn Rate (%)")
    axes[0].set_ylim(0, max(seg_rates) * 1.25)
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    for bar, val in zip(bars1, seg_rates):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")

    sat_labels = [r["segment"] for r in by_satisfaction]
    sat_rates = [r["churn_rate_pct"] for r in by_satisfaction]
    bars2 = axes[1].bar(sat_labels, sat_rates, color=["#c0392b", "#f0ad4e", "#2e7d32"], width=0.55)
    axes[1].set_title("Churn Rate by Satisfaction Score", fontsize=12, fontweight="bold", pad=12)
    axes[1].set_ylabel("Churn Rate (%)")
    axes[1].set_ylim(0, max(sat_rates) * 1.25)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    for bar, val in zip(bars2, sat_rates):
        axes[1].text(bar.get_x() + bar.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")

    plt.tight_layout()
    chart1_path = out_dir / "eda_segment_churn.png"
    plt.savefig(chart1_path, dpi=160)
    plt.close(fig)

    # Visualisation 2: Churn Rate by Tenure Band & Support Tickets
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    fig.patch.set_facecolor("#ffffff")

    ten_labels = [r["segment"] for r in by_tenure]
    ten_rates = [r["churn_rate_pct"] for r in by_tenure]
    bars3 = axes[0].bar(ten_labels, ten_rates, color=["#c0392b", "#e67e22", "#3498db", "#2e7d32"], width=0.55)
    axes[0].set_title("Churn Rate by Customer Tenure", fontsize=12, fontweight="bold", pad=12)
    axes[0].set_ylabel("Churn Rate (%)")
    axes[0].set_ylim(0, max(ten_rates) * 1.25)
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    for bar, val in zip(bars3, ten_rates):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")

    tkt_labels = [r["segment"] for r in by_tickets]
    tkt_rates = [r["churn_rate_pct"] for r in by_tickets]
    bars4 = axes[1].bar(tkt_labels, tkt_rates, color=["#2e7d32", "#f0ad4e", "#c0392b"], width=0.55)
    axes[1].set_title("Churn Rate by 90-Day Support Tickets", fontsize=12, fontweight="bold", pad=12)
    axes[1].set_ylabel("Churn Rate (%)")
    axes[1].set_ylim(0, max(tkt_rates) * 1.25)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    for bar, val in zip(bars4, tkt_rates):
        axes[1].text(bar.get_x() + bar.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")

    plt.tight_layout()
    chart2_path = out_dir / "eda_engagement_churn.png"
    plt.savefig(chart2_path, dpi=160)
    plt.close(fig)

    summary = {
        "total_customers": total_customers,
        "churned_customers": churned_customers,
        "retained_customers": retained_customers,
        "overall_churn_rate_pct": overall_churn_rate,
        "retention_rate_pct": round(100.0 - overall_churn_rate, 2),
        "avg_monthly_spend_inr": avg_monthly_spend,
        "monthly_revenue_at_risk_inr": monthly_revenue_at_risk,
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_customer_ids": int(df["Customer_ID"].duplicated().sum()),
        "missing_values": missing_counts,
        "dtypes": dtypes,
        "segments": {
            "customer_segment": by_segment,
            "satisfaction_band": by_satisfaction,
            "tenure_band": by_tenure,
            "ticket_band": by_tickets,
            "payment_failure_band": by_payment_fail,
            "region": by_region,
            "age_group": by_age_group,
        },
        "cohort_matrix": cohort_rows,
        "charts": [str(chart1_path), str(chart2_path)],
    }

    summary_path = out_dir / "eda_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    result = run_eda()
    print(
        f"EDA complete: {result['total_customers']} customers | "
        f"Churned: {result['churned_customers']} ({result['overall_churn_rate_pct']}%)"
    )
