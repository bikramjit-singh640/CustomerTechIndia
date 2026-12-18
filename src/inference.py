"""Activity 8 & 9: Model inference service separated from HTTP and storage layers."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd

from src.config import settings
from src.features import MODEL_FEATURES, prepare_feature_matrix
from src.retention import recommend_retention_actions

_MODEL_CACHE: dict | None = None


def load_model_bundle(model_path: Path | None = None, force_reload: bool = False) -> dict:
    """Load and cache the trained sklearn pipeline bundle, rebuilding if version-incompatible."""
    global _MODEL_CACHE
    target = model_path or settings.model_path
    if _MODEL_CACHE is None or force_reload:
        if target.exists():
            try:
                _MODEL_CACHE = joblib.load(target)
                return _MODEL_CACHE
            except Exception:
                pass
        if not settings.data_path.exists():
            raise FileNotFoundError(f"Trained model artefact not found at {target}")
        from src.train import train_and_evaluate

        train_and_evaluate(data_path=settings.data_path, model_path=target, outputs_dir=settings.outputs_dir)
        _MODEL_CACHE = joblib.load(target)
    return _MODEL_CACHE


def predict_customer_churn(customer_payload: dict, model_path: Path | None = None) -> dict:
    """Score a single customer profile and attach business retention guidance."""
    bundle = load_model_bundle(model_path=model_path)
    pipeline = bundle["pipeline"]

    row = {col: customer_payload.get(col) for col in MODEL_FEATURES}
    input_df = prepare_feature_matrix(pd.DataFrame([row]))

    churn_prob = float(pipeline.predict_proba(input_df)[0][1])
    churn_prob_rounded = round(churn_prob, 4)
    predicted_label = "Yes" if churn_prob >= 0.5 else "No"

    retention = recommend_retention_actions(customer_payload, churn_prob_rounded)

    return {
        "model_name": bundle["model_name"],
        "churn_probability": churn_prob_rounded,
        "churn_probability_pct": round(churn_prob_rounded * 100, 2),
        "predicted_churn": predicted_label,
        "risk_tier": retention["risk_tier"],
        "risk_drivers": retention["risk_drivers"],
        "recommended_actions": retention["recommended_actions"],
    }


def predict_batch(customers: list[dict], model_path: Path | None = None) -> dict:
    """Score multiple customer records in a single vectorised pipeline call."""
    if not customers:
        return {
            "total_scored": 0,
            "summary": {"high_risk": 0, "medium_risk": 0, "low_risk": 0},
            "results": [],
        }

    bundle = load_model_bundle(model_path=model_path)
    pipeline = bundle["pipeline"]

    rows = [{col: c.get(col) for col in MODEL_FEATURES} for c in customers]
    input_df = prepare_feature_matrix(pd.DataFrame(rows))
    probs = pipeline.predict_proba(input_df)[:, 1]

    scored = []
    counts = {"high_risk": 0, "medium_risk": 0, "low_risk": 0}
    for idx, (orig, prob) in enumerate(zip(customers, probs)):
        prob_round = round(float(prob), 4)
        retention = recommend_retention_actions(orig, prob_round)
        tier = retention["risk_tier"]
        counts[f"{tier.lower()}_risk"] += 1
        scored.append(
            {
                "Customer_ID": orig.get("Customer_ID") or f"BATCH-{idx + 1}",
                "Customer_Segment": orig.get("Customer_Segment", "Retail"),
                "Region": orig.get("Region", "North"),
                "Monthly_Spend_INR": float(orig.get("Monthly_Spend_INR", 0)),
                "churn_probability": prob_round,
                "churn_probability_pct": round(prob_round * 100, 2),
                "risk_tier": tier,
                "primary_driver": retention["risk_drivers"][0],
                "top_action": retention["recommended_actions"][0],
            }
        )

    return {
        "model_name": bundle["model_name"],
        "total_scored": len(scored),
        "summary": counts,
        "results": scored,
    }
