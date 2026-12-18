"""Activity 8 & 10: SQLite persistence layer for customers, prediction logs, and campaigns."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import settings


def _connect(db_path: Path | None = None) -> sqlite3.Connection:
    target = db_path or settings.db_path
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | None = None, data_path: Path | None = None) -> None:
    """Create tables and seed customer records & starter retention playbooks if empty."""
    csv_path = data_path or settings.data_path
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                region TEXT,
                age_group TEXT,
                subscription_tier TEXT,
                contract_type TEXT,
                tenure_months INTEGER,
                payment_method TEXT,
                auto_renewal TEXT,
                monthly_charges_inr REAL,
                total_charges_inr REAL,
                support_tickets_90d INTEGER,
                avg_weekly_logins REAL,
                days_since_last_login INTEGER,
                churned INTEGER
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                customer_id TEXT,
                subscription_tier TEXT,
                contract_type TEXT,
                churn_probability REAL NOT NULL,
                risk_tier TEXT NOT NULL,
                recommended_actions TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS retention_campaigns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                customer_id TEXT NOT NULL,
                playbook_title TEXT NOT NULL,
                risk_tier TEXT NOT NULL,
                churn_probability REAL NOT NULL,
                owner TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                notes TEXT DEFAULT ''
            )
            """
        )

        count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        if count == 0 and csv_path.exists():
            df = pd.read_csv(csv_path)
            cols = [
                "customer_id",
                "region",
                "age_group",
                "subscription_tier",
                "contract_type",
                "tenure_months",
                "payment_method",
                "auto_renewal",
                "monthly_charges_inr",
                "total_charges_inr",
                "support_tickets_90d",
                "avg_weekly_logins",
                "days_since_last_login",
                "churned",
            ]
            df[cols].to_sql("customers", conn, if_exists="append", index=False)

        camp_count = conn.execute("SELECT COUNT(*) FROM retention_campaigns").fetchone()[0]
        if camp_count == 0:
            now_iso = datetime.now(timezone.utc).isoformat()
            starter = [
                (
                    now_iso,
                    "CTI-10001",
                    "15% Loyalty Discount -> 1-Year Upgrade",
                    "High",
                    0.8618,
                    "Retention Pod A",
                    "In Progress",
                    "Month-to-Month Premium account flagged for early-tenure onboarding outreach.",
                ),
                (
                    now_iso,
                    "CTI-10009",
                    "Tier-2 Specialist 24h Callback",
                    "High",
                    0.7940,
                    "Support Escalations",
                    "Pending",
                    "3+ support tickets in last 90 days; priority resolution assigned.",
                ),
                (
                    now_iso,
                    "CTI-10014",
                    "INR 150 UPI AutoPay Migration Credit",
                    "Medium",
                    0.5120,
                    "Billing Success",
                    "Retained",
                    "Customer switched from Manual Invoice to UPI AutoPay.",
                ),
            ]
            conn.executemany(
                """
                INSERT INTO retention_campaigns (
                    created_at, customer_id, playbook_title, risk_tier,
                    churn_probability, owner, status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                starter,
            )
        conn.commit()


def _build_customer_filters(
    contract_type: str | None = None,
    subscription_tier: str | None = None,
    region: str | None = None,
    churned: int | None = None,
    search: str | None = None,
) -> tuple[str, list]:
    clause = " WHERE 1=1"
    params: list = []
    if contract_type:
        clause += " AND contract_type = ?"
        params.append(contract_type)
    if subscription_tier:
        clause += " AND subscription_tier = ?"
        params.append(subscription_tier)
    if region:
        clause += " AND region = ?"
        params.append(region)
    if churned is not None:
        clause += " AND churned = ?"
        params.append(churned)
    if search:
        clause += " AND (customer_id LIKE ? OR payment_method LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    return clause, params


def list_customers(
    limit: int = 25,
    offset: int = 0,
    contract_type: str | None = None,
    subscription_tier: str | None = None,
    region: str | None = None,
    churned: int | None = None,
    search: str | None = None,
    db_path: Path | None = None,
) -> list[dict]:
    """Query customer records with optional filters and offset pagination."""
    clause, params = _build_customer_filters(
        contract_type=contract_type,
        subscription_tier=subscription_tier,
        region=region,
        churned=churned,
        search=search,
    )
    query = f"SELECT * FROM customers{clause} ORDER BY customer_id ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def count_customers(
    contract_type: str | None = None,
    subscription_tier: str | None = None,
    region: str | None = None,
    churned: int | None = None,
    search: str | None = None,
    db_path: Path | None = None,
) -> int:
    """Count matching customer records for pagination UI."""
    clause, params = _build_customer_filters(
        contract_type=contract_type,
        subscription_tier=subscription_tier,
        region=region,
        churned=churned,
        search=search,
    )
    with _connect(db_path) as conn:
        return int(conn.execute(f"SELECT COUNT(*) FROM customers{clause}", params).fetchone()[0])


def get_customer(customer_id: str, db_path: Path | None = None) -> dict | None:
    """Fetch a single customer record by ID."""
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone()
        return dict(row) if row else None


def log_prediction(payload: dict, result: dict, db_path: Path | None = None) -> int:
    """Persist prediction outcome and recommended actions for auditability."""
    with _connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO prediction_logs (
                created_at, customer_id, subscription_tier, contract_type,
                churn_probability, risk_tier, recommended_actions
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                payload.get("customer_id") or "AD-HOC",
                payload.get("subscription_tier"),
                payload.get("contract_type"),
                result["churn_probability"],
                result["risk_tier"],
                json.dumps(result["recommended_actions"]),
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_recent_predictions(limit: int = 20, db_path: Path | None = None) -> list[dict]:
    """Return latest logged churn predictions."""
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM prediction_logs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        records = []
        for r in rows:
            item = dict(r)
            item["recommended_actions"] = json.loads(item["recommended_actions"])
            records.append(item)
        return records


def list_campaigns(status: str | None = None, db_path: Path | None = None) -> list[dict]:
    """Return retention campaign items ordered newest first."""
    query = "SELECT * FROM retention_campaigns"
    params: list = []
    if status:
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY id DESC"
    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def create_campaign(campaign: dict, db_path: Path | None = None) -> dict:
    """Create a new retention action assignment in SQLite."""
    now_iso = datetime.now(timezone.utc).isoformat()
    with _connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO retention_campaigns (
                created_at, customer_id, playbook_title, risk_tier,
                churn_probability, owner, status, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now_iso,
                campaign["customer_id"],
                campaign["playbook_title"],
                campaign["risk_tier"],
                float(campaign["churn_probability"]),
                campaign.get("owner", "Retention Pod A"),
                campaign.get("status", "Pending"),
                campaign.get("notes", ""),
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM retention_campaigns WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return dict(row)


def update_campaign_status(
    campaign_id: int,
    status: str,
    notes: str | None = None,
    db_path: Path | None = None,
) -> dict | None:
    """Update status (and optional notes) of a retention campaign record."""
    with _connect(db_path) as conn:
        if notes is not None:
            conn.execute(
                "UPDATE retention_campaigns SET status = ?, notes = ? WHERE id = ?",
                (status, notes, campaign_id),
            )
        else:
            conn.execute(
                "UPDATE retention_campaigns SET status = ? WHERE id = ?",
                (status, campaign_id),
            )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM retention_campaigns WHERE id = ?", (campaign_id,)
        ).fetchone()
        return dict(row) if row else None


def get_db_counts(db_path: Path | None = None) -> dict:
    """Return summary table counts for operational monitoring."""
    with _connect(db_path) as conn:
        customers = int(conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0])
        predictions = int(conn.execute("SELECT COUNT(*) FROM prediction_logs").fetchone()[0])
        campaigns = int(conn.execute("SELECT COUNT(*) FROM retention_campaigns").fetchone()[0])
        return {
            "customers": customers,
            "prediction_logs": predictions,
            "retention_campaigns": campaigns,
        }
