"""Activity 5: Leakage-free feature selection and scikit-learn preprocessing."""

from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET_COLUMN = "churned"

# Excluded fields:
# - customer_id: unique identifier causing memorisation without generalisation
# - exit_survey_sent: recorded only after cancellation (direct target leakage)
EXCLUDED_COLUMNS = ["customer_id", "exit_survey_sent"]

NUMERIC_FEATURES = [
    "tenure_months",
    "monthly_charges_inr",
    "total_charges_inr",
    "support_tickets_90d",
    "avg_weekly_logins",
    "days_since_last_login",
]

CATEGORICAL_FEATURES = [
    "region",
    "age_group",
    "subscription_tier",
    "contract_type",
    "payment_method",
    "auto_renewal",
]

MODEL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def prepare_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Return strictly allowed predictor columns, dropping IDs, target, and leakage fields."""
    missing_cols = [col for col in MODEL_FEATURES if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required model feature columns: {missing_cols}")
    return df[MODEL_FEATURES].copy()


def build_preprocessor() -> ColumnTransformer:
    """Build ColumnTransformer fitted strictly on training folds to avoid leakage."""
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, NUMERIC_FEATURES),
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )
