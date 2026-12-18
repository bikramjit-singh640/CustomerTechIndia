"""Activity 5: Leakage-free feature selection aligned with the Data Dictionary."""

from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET_COLUMN = "Churned"

# Customer_ID is a unique identifier with zero generalisable predictive power.
EXCLUDED_COLUMNS = ["Customer_ID"]

NUMERIC_FEATURES = [
    "Tenure_Months",
    "Monthly_Spend_INR",
    "Transactions_90D",
    "Support_Tickets_90D",
    "Avg_Response_Hours",
    "Satisfaction_Score",
    "App_Logins_30D",
    "Days_Since_Last_Purchase",
    "Discount_Usage_Pct",
    "Payment_Failures_90D",
]

CATEGORICAL_FEATURES = [
    "Age_Group",
    "Region",
    "Customer_Segment",
]

MODEL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def prepare_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Return strictly allowed predictor columns with pandas 2.x/3.x-safe dtypes."""
    missing_cols = [col for col in MODEL_FEATURES if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required model feature columns: {missing_cols}")
    out = df[MODEL_FEATURES].copy()
    for col in NUMERIC_FEATURES:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    for col in CATEGORICAL_FEATURES:
        out[col] = out[col].where(out[col].notna(), None).astype(object)
    return out


def encode_target(series: pd.Series) -> pd.Series:
    """Convert Yes/No target values safely across pandas 2.x and 3.x dtypes."""
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(int)
    mapped = series.astype(str).str.strip().map({"Yes": 1, "No": 0, "1": 1, "0": 0})
    if mapped.isna().any():
        raise ValueError("Unsupported target value in Churned column; expected Yes or No.")
    return mapped.astype(int)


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
