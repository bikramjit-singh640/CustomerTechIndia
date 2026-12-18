"""Activity 6 & 7: Model training, candidate comparison, evaluation, and artefact export."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.config import settings
from src.features import TARGET_COLUMN, build_preprocessor, encode_target, prepare_feature_matrix


def _evaluate_model(model: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> dict:
    """Compute classification metrics and confusion matrix counts."""
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    return {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
        "confusion_matrix": {
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp),
        },
    }


def _save_confusion_matrix_plot(cm_dict: dict, out_path: Path, title: str) -> None:
    """Render and save a labelled confusion matrix heatmap."""
    matrix = np.array([[cm_dict["tn"], cm_dict["fp"]], [cm_dict["fn"], cm_dict["tp"]]])
    labels = [["True Negative\n(Retained)", "False Positive\n(False Alarm)"],
              ["False Negative\n(Missed Churn)", "True Positive\n(Caught Churn)"]]

    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    im = ax.imshow(matrix, cmap="Blues")
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["Predicted: No Churn (0)", "Predicted: Churn (1)"])
    ax.set_yticklabels(["Actual:\nNo Churn (0)", "Actual:\nChurn (1)"])
    ax.set_title(title, fontsize=12, fontweight="bold", pad=12)

    thresh = matrix.max() / 2.0
    for i in range(2):
        for j in range(2):
            color = "white" if matrix[i, j] > thresh else "black"
            ax.text(
                j,
                i,
                f"{matrix[i, j]}\n{labels[i][j]}",
                ha="center",
                va="center",
                color=color,
                fontsize=9.5,
                fontweight="bold",
            )
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    plt.tight_layout()
    plt.savefig(out_path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def _extract_feature_drivers(model: Pipeline, out_path: Path) -> list[dict]:
    """Extract top feature drivers (coefficients or importances) and save bar chart."""
    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]
    feature_names = list(preprocessor.get_feature_names_out())
    clean_names = [n.replace("num__", "").replace("cat__", "") for n in feature_names]

    if hasattr(classifier, "coef_"):
        raw_weights = classifier.coef_[0]
        importance = np.abs(raw_weights)
        signed = raw_weights
        metric_label = "Absolute Log-Odds Coefficient"
    else:
        importance = classifier.feature_importances_
        signed = importance
        metric_label = "Gini Feature Importance"

    order = np.argsort(importance)[::-1][:10]
    top_drivers = [
        {
            "feature": clean_names[i],
            "importance": round(float(importance[i]), 4),
            "signed_effect": round(float(signed[i]), 4),
        }
        for i in order
    ]

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    plot_names = [d["feature"] for d in reversed(top_drivers)]
    plot_vals = [d["importance"] for d in reversed(top_drivers)]
    colors = [
        "#c0392b" if d["signed_effect"] >= 0 else "#2e7d32"
        for d in reversed(top_drivers)
    ]
    ax.barh(plot_names, plot_vals, color=colors)
    ax.set_title("Top 10 Churn Prediction Drivers", fontsize=12, fontweight="bold")
    ax.set_xlabel(metric_label)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close(fig)
    return top_drivers


def train_and_evaluate(
    data_path: Path | None = None,
    model_path: Path | None = None,
    outputs_dir: Path | None = None,
) -> dict:
    """Split data 80/20 stratified, compare two classifiers, and save the winning pipeline."""
    src_path = data_path or settings.data_path
    artefact_path = model_path or settings.model_path
    out_dir = outputs_dir or settings.outputs_dir
    artefact_path.parent.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(src_path)
    X = prepare_feature_matrix(df)
    y = encode_target(df[TARGET_COLUMN])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    candidates = {
        "LogisticRegression": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "classifier",
                    LogisticRegression(
                        class_weight="balanced",
                        max_iter=1000,
                        C=1.0,
                        random_state=42,
                    ),
                ),
            ]
        ),
        "RandomForestClassifier": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "classifier",
                    RandomForestClassifier(
                        n_estimators=200,
                        max_depth=8,
                        min_samples_leaf=4,
                        class_weight="balanced",
                        random_state=42,
                    ),
                ),
            ]
        ),
    }

    results = {}
    trained_pipelines = {}
    for name, pipe in candidates.items():
        pipe.fit(X_train, y_train)
        results[name] = _evaluate_model(pipe, X_test, y_test)
        trained_pipelines[name] = pipe

    # Select winning model by F1-score (primary metric balancing precision and recall)
    selected_name = max(results.keys(), key=lambda m: (results[m]["f1_score"], results[m]["roc_auc"]))
    selected_pipeline = trained_pipelines[selected_name]
    selected_metrics = results[selected_name]

    joblib.dump(
        {
            "model_name": selected_name,
            "pipeline": selected_pipeline,
            "metrics": selected_metrics,
        },
        artefact_path,
    )

    cm_path = out_dir / "confusion_matrix.png"
    _save_confusion_matrix_plot(
        selected_metrics["confusion_matrix"],
        cm_path,
        f"Confusion Matrix ({selected_name} | Test n={len(y_test)})",
    )

    fi_path = out_dir / "feature_importance.png"
    top_drivers = _extract_feature_drivers(selected_pipeline, fi_path)

    report = {
        "split": {
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "train_churn_rate_pct": round(float(y_train.mean() * 100), 2),
            "test_churn_rate_pct": round(float(y_test.mean() * 100), 2),
            "stratified": True,
            "random_state": 42,
        },
        "selected_model": selected_name,
        "selected_metrics": selected_metrics,
        "candidate_comparison": results,
        "top_drivers": top_drivers,
        "artefacts": {
            "model_path": str(artefact_path),
            "confusion_matrix_plot": str(cm_path),
            "feature_importance_plot": str(fi_path),
        },
    }

    metrics_path = out_dir / "model_metrics.json"
    metrics_path.write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    summary = train_and_evaluate()
    m = summary["selected_metrics"]
    print(
        f"Selected Model: {summary['selected_model']} | "
        f"Acc={m['accuracy']:.4f}, Prec={m['precision']:.4f}, "
        f"Rec={m['recall']:.4f}, F1={m['f1_score']:.4f}, AUC={m['roc_auc']:.4f}"
    )
