"""Generate a deterministic, realistic CustomerTech India customer churn dataset."""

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
    """Create a realistic anonymised subscription dataset for CustomerTech India.

    Includes:
    - Non-predictive identifier (`customer_id`) for exclusion testing
    - Realistic missingness (~2.5% in `total_charges_inr`, ~1.5% in `avg_weekly_logins`)
    - Post-outcome leakage column (`exit_survey_sent`) intentionally excluded during training
    - Class imbalance (~27% churn rate) driven by contract, tenure, tickets, logins, and payment type
    """
    rng = np.random.default_rng(seed)

    customer_ids = [f"CTI-{10001 + i}" for i in range(n_customers)]
    regions = rng.choice(["North", "South", "West", "East"], size=n_customers, p=[0.28, 0.30, 0.25, 0.17])
    age_groups = rng.choice(["18-25", "26-35", "36-50", "51+"], size=n_customers, p=[0.20, 0.42, 0.26, 0.12])
    subscription_tiers = rng.choice(["Basic", "Standard", "Premium"], size=n_customers, p=[0.40, 0.38, 0.22])
    contract_types = rng.choice(["Month-to-Month", "One Year", "Two Year"], size=n_customers, p=[0.52, 0.28, 0.20])
    payment_methods = rng.choice(
        ["UPI", "Auto-Debit Card", "Net Banking", "Manual Invoice"],
        size=n_customers,
        p=[0.36, 0.28, 0.18, 0.18],
    )

    # Tenure depends realistically on contract type
    tenure_months = np.zeros(n_customers, dtype=int)
    for i, ctype in enumerate(contract_types):
        if ctype == "Month-to-Month":
            tenure_months[i] = int(rng.integers(1, 30))
        elif ctype == "One Year":
            tenure_months[i] = int(rng.integers(6, 54))
        else:
            tenure_months[i] = int(rng.integers(18, 73))

    tier_base_price = {"Basic": 499.0, "Standard": 1199.0, "Premium": 2499.0}
    monthly_charges = np.array(
        [
            round(tier_base_price[t] + float(rng.normal(0, 90)), 2)
            for t in subscription_tiers
        ]
    )
    monthly_charges = np.clip(monthly_charges, 349.0, 3299.0)

    auto_renewal = np.where(
        (contract_types != "Month-to-Month") | (payment_methods == "Auto-Debit Card"),
        rng.choice(["Yes", "No"], size=n_customers, p=[0.84, 0.16]),
        rng.choice(["Yes", "No"], size=n_customers, p=[0.42, 0.58]),
    )

    avg_weekly_logins = np.round(
        np.clip(
            rng.normal(8.5, 4.2, size=n_customers)
            + np.where(subscription_tiers == "Premium", 2.0, 0.0)
            - np.where(contract_types == "Month-to-Month", 1.5, 0.0),
            0.2,
            25.0,
        ),
        1,
    )

    days_since_last_login = np.clip(
        np.round(28 - avg_weekly_logins * 1.4 + rng.normal(0, 8, size=n_customers)).astype(int),
        0,
        90,
    )

    support_tickets_90d = np.clip(
        rng.poisson(lam=np.where(contract_types == "Month-to-Month", 2.1, 1.0)),
        0,
        9,
    )

    total_charges = np.round(
        monthly_charges * tenure_months * rng.uniform(0.94, 1.04, size=n_customers),
        2,
    )

    # True underlying churn logit (realistic business patterns without deterministic perfection)
    logit = (
        -2.25
        + np.where(contract_types == "Month-to-Month", 1.35, 0.0)
        + np.where(contract_types == "Two Year", -1.25, 0.0)
        + np.where(tenure_months <= 6, 0.95, 0.0)
        + np.where(tenure_months >= 24, -0.70, 0.0)
        + 0.42 * support_tickets_90d
        - 0.14 * avg_weekly_logins
        + 0.032 * days_since_last_login
        + np.where(payment_methods == "Manual Invoice", 0.58, 0.0)
        + np.where(auto_renewal == "No", 0.62, 0.0)
        + np.where((subscription_tiers == "Basic") & (monthly_charges > 580), 0.30, 0.0)
        + rng.normal(0, 0.35, size=n_customers)
    )
    churn_prob = 1.0 / (1.0 + np.exp(-logit))
    churned = (rng.uniform(0, 1, size=n_customers) < churn_prob).astype(int)

    # Post-churn leakage column (only happens AFTER churn; must be excluded in Activity 5)
    exit_survey_sent = np.where(
        churned == 1,
        rng.choice(["Yes", "No"], size=n_customers, p=[0.92, 0.08]),
        "No",
    )

    df = pd.DataFrame(
        {
            "customer_id": customer_ids,
            "region": regions,
            "age_group": age_groups,
            "subscription_tier": subscription_tiers,
            "contract_type": contract_types,
            "tenure_months": tenure_months,
            "payment_method": payment_methods,
            "auto_renewal": auto_renewal,
            "monthly_charges_inr": monthly_charges,
            "total_charges_inr": total_charges,
            "support_tickets_90d": support_tickets_90d,
            "avg_weekly_logins": avg_weekly_logins,
            "days_since_last_login": days_since_last_login,
            "exit_survey_sent": exit_survey_sent,
            "churned": churned,
        }
    )

    # Inject realistic data-quality imperfections (~2.5% missing total_charges, ~1.5% missing logins)
    missing_charges_idx = rng.choice(n_customers, size=int(n_customers * 0.025), replace=False)
    missing_logins_idx = rng.choice(n_customers, size=int(n_customers * 0.015), replace=False)
    df.loc[missing_charges_idx, "total_charges_inr"] = np.nan
    df.loc[missing_logins_idx, "avg_weekly_logins"] = np.nan

    target_path = output_path or settings.data_path
    target_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target_path, index=False)
    return df


if __name__ == "__main__":
    generated = generate_customertech_dataset()
    churn_rate = generated["churned"].mean() * 100
    print(f"Generated {len(generated)} rows at {settings.data_path} | Churn Rate: {churn_rate:.2f}%")
