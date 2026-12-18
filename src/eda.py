"""Activity 3 & 4: Dataset profiling, KPI calculation, and exploratory visualisations."""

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
        df.groupby(group_col, observed=False)["churned"]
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

    total_customers = int(len(df))
    churned_customers = int(df["churned"].sum())
    retained_customers = total_customers - churned_customers
    overall_churn_rate = round(churned_customers / total_customers * 100, 2)
    avg_monthly_charge = round(float(df["monthly_charges_inr"].mean()), 2)
    monthly_revenue_at_risk = round(float(df.loc[df["churned"] == 1, "monthly_charges_inr"].sum()), 2)

    missing_counts = {col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0}
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}

    # Derived bands for exploratory segment comparisons
    working_df = df.copy()
    working_df["tenure_band"] = pd.cut(
        working_df["tenure_months"],
        bins=[0, 6, 12, 24, 100],
        labels=["0-6m", "7-12m", "13-24m", "25m+"],
    )
    working_df["ticket_band"] = pd.cut(
        working_df["support_tickets_90d"],
        bins=[-1, 0, 2, 20],
        labels=["0 Tickets", "1-2 Tickets", "3+ Tickets"],
    )

    by_contract = compute_segment_churn(working_df, "contract_type")
    by_tier = compute_segment_churn(working_df, "subscription_tier")
    by_payment = compute_segment_churn(working_df, "payment_method")
    by_auto_renewal = compute_segment_churn(working_df, "auto_renewal")
    by_tenure = compute_segment_churn(working_df, "tenure_band")
    by_tickets = compute_segment_churn(working_df, "ticket_band")
    by_region = compute_segment_churn(working_df, "region")

    # Cohort Matrix: tenure_band x contract_type
    cohort_rows = []
    cohort_grouped = (
        working_df.groupby(["tenure_band", "contract_type"], observed=False)
        .agg(
            total_customers=("churned", "count"),
            churned_customers=("churned", "sum"),
            monthly_revenue_inr=("monthly_charges_inr", "sum"),
        )
        .reset_index()
    )
    for _, crow in cohort_grouped.iterrows():
        tot = int(crow["total_customers"])
        ch = int(crow["churned_customers"])
        cohort_rows.append(
            {
                "tenure_band": str(crow["tenure_band"]),
                "contract_type": str(crow["contract_type"]),
                "total_customers": tot,
                "churned_customers": ch,
                "churn_rate_pct": round(ch / tot * 100, 2) if tot else 0.0,
                "monthly_revenue_inr": round(float(crow["monthly_revenue_inr"]), 2),
            }
        )

    # Visualisation 1: Churn Rate by Contract Type & Payment Method
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    fig.patch.set_facecolor("#ffffff")

    contract_labels = [r["segment"] for r in by_contract]
    contract_rates = [r["churn_rate_pct"] for r in by_contract]
    bars1 = axes[0].bar(contract_labels, contract_rates, color=["#d9534f", "#f0ad4e", "#2e7d32"], width=0.55)
    axes[0].set_title("Churn Rate by Contract Type", fontsize=12, fontweight="bold", pad=12)
    axes[0].set_ylabel("Churn Rate (%)")
    axes[0].set_ylim(0, max(contract_rates) * 1.25)
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    for bar, val in zip(bars1, contract_rates):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")

    pay_labels = [r["segment"] for r in by_payment]
    pay_rates = [r["churn_rate_pct"] for r in by_payment]
    bars2 = axes[1].bar(pay_labels, pay_rates, color=["#4a90d9", "#2e7d32", "#7b8a8b", "#c0392b"], width=0.55)
    axes[1].set_title("Churn Rate by Payment Method", fontsize=12, fontweight="bold", pad=12)
    axes[1].set_ylabel("Churn Rate (%)")
    axes[1].set_ylim(0, max(pay_rates) * 1.25)
    axes[1].tick_params(axis="x", rotation=12)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    for bar, val in zip(bars2, pay_rates):
        axes[1].text(bar.get_x() + bar.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")

    plt.tight_layout()
    chart1_path = out_dir / "eda_contract_churn.png"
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
        "avg_monthly_charges_inr": avg_monthly_charge,
        "monthly_revenue_at_risk_inr": monthly_revenue_at_risk,
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_customer_ids": int(df["customer_id"].duplicated().sum()),
        "missing_values": missing_counts,
        "dtypes": dtypes,
        "segments": {
            "contract_type": by_contract,
            "subscription_tier": by_tier,
            "payment_method": by_payment,
            "auto_renewal": by_auto_renewal,
            "tenure_band": by_tenure,
            "ticket_band": by_tickets,
            "region": by_region,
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
