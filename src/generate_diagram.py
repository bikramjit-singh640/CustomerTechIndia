"""Activity 8 & 10: Generate a clean layered Software & Cloud-Native Architecture Diagram."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt


def generate_architecture_diagram(out_path: Path) -> None:
    """Draw a clear 3-tier + Cloud-Native container architecture diagram."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(13, 7.6))
    fig.patch.set_facecolor("#ffffff")
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    # Title
    ax.text(
        6.5, 7.22,
        "CustomerTech India — Software, Data & Cloud-Native Architecture",
        ha="center", va="center", fontsize=14, fontweight="bold", color="#0f2947",
    )
    ax.text(
        6.5, 6.90,
        "Project BCA-S6-MAJOR-AI-001 | Clean Separation: Interface | API & ML Service | Data & Artefact Persistence",
        ha="center", va="center", fontsize=9.5, color="#475569",
    )

    # Outer Docker Container Boundary
    container = patches.FancyBboxPatch(
        (0.45, 0.45), 12.1, 6.1,
        boxstyle="round,pad=0.12,rounding_size=0.18",
        linewidth=1.8, linestyle="--", edgecolor="#2563eb", facecolor="#f8fafc",
    )
    ax.add_patch(container)
    ax.text(0.68, 6.32, "Multi-Stage Docker Container (Node 20 Builder -> Python 3.11-slim | Non-root appuser | Port 8000)", fontsize=9.2, fontweight="bold", color="#1d4e89")

    def draw_box(x, y, w, h, title, body, fc, ec, title_color="#0f2947"):
        box = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            linewidth=1.5, edgecolor=ec, facecolor=fc,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="center", fontsize=10, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + (h - 0.42) / 2, body, ha="center", va="center", fontsize=8.4, color="#1e293b", linespacing=1.35)

    # Layer 1: Presentation / Interface Layer
    draw_box(
        0.8, 4.35, 3.3, 1.65,
        "1. React 18 MVI UI (11 Screens)",
        "frontend/src/ (Vite SPA)\n• MVI Store (State/Intents/Reducer)\n• Dual Theme + ⌘K Command Bar\n• Simulator, Batch CSV, Cohorts\n• Playbooks, Ops & Copyright",
        "#e0f2fe", "#0284c7",
    )

    # Layer 2: API Gateway & Application Layer
    draw_box(
        4.85, 4.35, 3.35, 1.65,
        "2. API & Validation Layer",
        "FastAPI (app/main.py)\n• GET /health & /api/ops-status\n• GET /api/analytics & /cohorts\n• POST /api/predict & -batch\n• CRUD /api/campaigns",
        "#ede9fe", "#7c3aed",
    )

    # Layer 3: Business Logic & ML Inference Layer
    draw_box(
        8.9, 4.35, 3.3, 1.65,
        "3. ML & Retention Service",
        "src/inference.py + retention.py\n• Single & Vectorised Batch Scoring\n• Risk Tier (High/Med/Low)\n• Action Recommendation Engine",
        "#dcfce7", "#16a34a",
    )

    # Offline Training Pipeline Box
    draw_box(
        0.8, 1.15, 3.4, 2.15,
        "Offline Analytics & Training",
        "src/generate_data.py -> eda.py\nsrc/features.py -> train.py\n• Missing Imputation & Scaling\n• Leakage Exclusion (ID, Survey)\n• 80/20 Stratified Split\n• Confusion Matrix & Metrics",
        "#fff7ed", "#ea580c",
    )

    # Persistent Storage & Model Artefacts
    draw_box(
        4.85, 1.15, 3.55, 2.15,
        "Data & Model Storage Layer",
        "Persistent Volume Mounts\n• data/customertech_churn.csv\n• data/retention.db (SQLite:\n  customers, logs & campaigns)\n• models/churn_model.joblib\n• outputs/*.json, *.png",
        "#fef9c3", "#ca8a04",
    )

    # Cloud-Native Config & Monitoring
    draw_box(
        9.05, 1.15, 3.15, 2.15,
        "Cloud-Native Config & Ops",
        "src/config.py + .env + Compose\n• Env Vars & Secret Injection\n• Non-hardcoded Thresholds\n• /health Liveness Check\n• Structured API Logs\n• Stateless Horizontal Scaling",
        "#f1f5f9", "#475569",
    )

    # Arrows
    arrow_kw = dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", lw=1.6, color="#334155")
    lbl_box = dict(facecolor="#f8fafc", edgecolor="none", pad=1.5)
    # UI <-> API
    ax.annotate("", xy=(4.78, 5.18), xytext=(4.18, 5.18), arrowprops=arrow_kw)
    ax.annotate("", xy=(4.18, 4.95), xytext=(4.78, 4.95), arrowprops=arrow_kw)
    ax.text(4.48, 5.42, "REST\nJSON", ha="center", va="center", fontsize=7.2, color="#334155", fontweight="bold", bbox=lbl_box)

    # API <-> ML Service
    ax.annotate("", xy=(8.83, 5.18), xytext=(8.27, 5.18), arrowprops=arrow_kw)
    ax.annotate("", xy=(8.27, 4.95), xytext=(8.83, 4.95), arrowprops=arrow_kw)
    ax.text(8.55, 5.38, "Score", ha="center", va="center", fontsize=7.4, color="#334155", fontweight="bold", bbox=lbl_box)

    # Training -> Storage
    ax.annotate("", xy=(4.78, 2.22), xytext=(4.28, 2.22), arrowprops=arrow_kw)
    ax.text(4.53, 2.50, "Save\nArtefact", ha="center", va="center", fontsize=7.1, color="#334155", fontweight="bold", bbox=lbl_box)

    # API -> Storage (DB Read/Write)
    ax.annotate("", xy=(6.55, 3.38), xytext=(6.55, 4.28), arrowprops=arrow_kw)
    ax.text(6.55, 3.84, "SQLite R/W\n& KPI JSON", ha="center", va="center", fontsize=7.3, color="#334155", fontweight="bold", bbox=lbl_box)

    # ML Service -> Storage (Load model)
    ax.annotate("", xy=(8.48, 2.85), xytext=(10.2, 4.28), arrowprops=arrow_kw)
    ax.text(9.58, 3.74, "Load .joblib", ha="center", va="center", fontsize=7.3, color="#334155", fontweight="bold", bbox=lbl_box)

    # Config -> API
    ax.annotate("", xy=(7.95, 4.28), xytext=(9.4, 3.38), arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.35", lw=1.3, linestyle=":", color="#64748b"))
    ax.text(8.62, 3.92, "Env Config", ha="center", va="center", fontsize=7.0, color="#475569", fontweight="bold", bbox=lbl_box)

    plt.tight_layout()
    plt.savefig(out_path, dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "docs" / "architecture_diagram.png"
    generate_architecture_diagram(target)
    print(f"Architecture diagram saved to {target}")
