"""Generate CustomerTech India churn dataset matching the official 15-column Data Dictionary."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import settings


def generate_customertech_dataset(
    n_customers: int = 1500,
    seed: int = 42,
    output_path: Path | None = None,
) -> pd.DataFrame:
    """Create a realistic anonymised dataset strictly matching the Data Dictionary schema.

    Exact Columns:
    Customer_ID, Age_Group, Region, Customer_Segment, Tenure_Months, Monthly_Spend_INR,
    Transactions_90D, Support_Tickets_90D, Avg_Response_Hours, Satisfaction_Score,
    App_Logins_30D, Days_Since_Last_Purchase, Discount_Usage_Pct, Payment_Failures_90D, Churned
    """
    rng = np.random.default_rng(seed)

    customer_ids = [f"CTI-{10001 + i}" for i in range(n_customers)]
    age_groups = rng.choice(["18-25", "26-35", "36-50", "51+"], size=n_customers, p=[0.20, 0.42, 0.26, 0.12])
    regions = rng.choice(["North", "South", "West", "East"], size=n_customers, p=[0.28, 0.30, 0.25, 0.17])
    segments = rng.choice(["Retail", "SMB", "Enterprise"], size=n_customers, p=[0.50, 0.32, 0.18])

    tenure_months = np.zeros(n_customers, dtype=int)
    monthly_spend = np.zeros(n_customers, dtype=float)
    for i, seg in enumerate(segments):
        if seg == "Retail":
            tenure_months[i] = int(rng.integers(1, 36))
            monthly_spend[i] = round(float(np.clip(rng.normal(799, 220), 299, 2499)), 2)
        elif seg == "SMB":
            tenure_months[i] = int(rng.integers(3, 54))
            monthly_spend[i] = round(float(np.clip(rng.normal(2499, 650), 999, 5999)), 2)
        else:
            tenure_months[i] = int(rng.integers(10, 73))
            monthly_spend[i] = round(float(np.clip(rng.normal(6499, 1400), 2999, 14999)), 2)

    app_logins_30d = np.clip(
        np.round(
            rng.normal(18, 9, size=n_customers)
            + np.where(segments == "Enterprise", 8, 0)
            - np.where(segments == "Retail", 3, 0)
        ).astype(int),
        0,
        65,
    )

    transactions_90d = np.clip(
        np.round(app_logins_30d * 0.45 + rng.normal(2, 3, size=n_customers)).astype(int),
        0,
        40,
    )

    days_since_last_purchase = np.clip(
        np.round(38 - transactions_90d * 1.6 + rng.normal(0, 10, size=n_customers)).astype(int),
        0,
        90,
    )

    support_tickets_90d = np.clip(
        rng.poisson(lam=np.where(segments == "Retail", 1.9, 1.1)),
        0,
        9,
    )

    avg_response_hours = np.round(
        np.clip(
            rng.normal(12.0, 6.5, size=n_customers)
            + support_tickets_90d * 2.8
            - np.where(segments == "Enterprise", 4.5, 0.0),
            1.0,
            72.0,
        ),
        1,
    )

    payment_failures_90d = np.clip(
        rng.poisson(lam=np.where(segments == "Retail", 0.55, 0.25)),
        0,
        5,
    )

    discount_usage_pct = np.round(
        np.clip(
            rng.normal(24.0, 15.0, size=n_customers)
            + np.where(segments == "Retail", 8.0, -5.0),
            0.0,
            95.0,
        ),
        1,
    )

    # Satisfaction Score (1-5) inversely linked to tickets, response delay, and payment failures
    raw_sat = (
        4.3
        - 0.38 * support_tickets_90d
        - 0.025 * avg_response_hours
        - 0.35 * payment_failures_90d
        + 0.02 * np.minimum(app_logins_30d, 30)
        + rng.normal(0, 0.6, size=n_customers)
    )
    satisfaction_score = np.clip(np.round(raw_sat), 1, 5).astype(float)

    # Realistic underlying churn probability logit
    logit = (
        -0.55
        + np.where(segments == "Retail", 0.75, 0.0)
        + np.where(segments == "Enterprise", -0.85, 0.0)
        + np.where(tenure_months <= 6, 0.90, 0.0)
        + np.where(tenure_months >= 24, -0.65, 0.0)
        + 0.36 * support_tickets_90d
        + 0.032 * avg_response_hours
        - 0.65 * (satisfaction_score - 3.0)
        - 0.045 * app_logins_30d
        + 0.025 * days_since_last_purchase
        + 0.55 * payment_failures_90d
        + 0.012 * discount_usage_pct
        + rng.normal(0, 0.35, size=n_customers)
    )
    churn_prob = 1.0 / (1.0 + np.exp(-logit))
    churned_labels = np.where(rng.uniform(0, 1, size=n_customers) < churn_prob, "Yes", "No")

    df = pd.DataFrame(
        {
            "Customer_ID": customer_ids,
            "Age_Group": age_groups,
            "Region": regions,
            "Customer_Segment": segments,
            "Tenure_Months": tenure_months,
            "Monthly_Spend_INR": monthly_spend,
            "Transactions_90D": transactions_90d,
            "Support_Tickets_90D": support_tickets_90d,
            "Avg_Response_Hours": avg_response_hours,
            "Satisfaction_Score": satisfaction_score,
            "App_Logins_30D": app_logins_30d,
            "Days_Since_Last_Purchase": days_since_last_purchase,
            "Discount_Usage_Pct": discount_usage_pct,
            "Payment_Failures_90D": payment_failures_90d,
            "Churned": churned_labels,
        }
    )

    # Inject realistic missing values (~2.4% Satisfaction_Score, ~1.8% Avg_Response_Hours, ~1.4% Discount_Usage_Pct)
    miss_sat = rng.choice(n_customers, size=int(n_customers * 0.024), replace=False)
    miss_resp = rng.choice(n_customers, size=int(n_customers * 0.018), replace=False)
    miss_disc = rng.choice(n_customers, size=int(n_customers * 0.014), replace=False)
    df.loc[miss_sat, "Satisfaction_Score"] = np.nan
    df.loc[miss_resp, "Avg_Response_Hours"] = np.nan
    df.loc[miss_disc, "Discount_Usage_Pct"] = np.nan

    target_path = output_path or settings.data_path
    target_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target_path, index=False)
    return df


if __name__ == "__main__":
    generated = generate_customertech_dataset()
    churn_rate = (generated["Churned"] == "Yes").mean() * 100
    print(f"Generated {len(generated)} rows at {settings.data_path} | Churn Rate: {churn_rate:.2f}%")
