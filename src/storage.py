"""Activity 8 & 10: SQLite persistence layer matching the official Data Dictionary."""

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
        # Rebuild customers table cleanly if schema differs from official Data Dictionary
        existing_cols = [
            r[1] for r in conn.execute("PRAGMA table_info(customers)").fetchall()
        ]
        if existing_cols and "Customer_Segment" not in existing_cols:
            conn.execute("DROP TABLE customers")
            conn.execute("DROP TABLE IF EXISTS prediction_logs")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                Customer_ID TEXT PRIMARY KEY,
                Age_Group TEXT,
                Region TEXT,
                Customer_Segment TEXT,
                Tenure_Months INTEGER,
                Monthly_Spend_INR REAL,
                Transactions_90D INTEGER,
                Support_Tickets_90D INTEGER,
                Avg_Response_Hours REAL,
                Satisfaction_Score REAL,
                App_Logins_30D INTEGER,
                Days_Since_Last_Purchase INTEGER,
                Discount_Usage_Pct REAL,
                Payment_Failures_90D INTEGER,
                Churned TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                Customer_ID TEXT,
                Customer_Segment TEXT,
                Region TEXT,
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
            df.to_sql("customers", conn, if_exists="append", index=False)

        camp_count = conn.execute("SELECT COUNT(*) FROM retention_campaigns").fetchone()[0]
        if camp_count == 0:
            now_iso = datetime.now(timezone.utc).isoformat()
            starter = [
                (
                    now_iso,
                    "CTI-10001",
                    "Assign senior Account Recovery callback within 24h with service credit.",
                    "High",
                    0.8420,
                    "Retention Pod A",
                    "In Progress",
                    "Low Satisfaction_Score and elevated Support_Tickets_90D.",
                ),
                (
                    now_iso,
                    "CTI-10009",
                    "Escalate open issues to priority Tier-2 Support queue under 4h SLA.",
                    "High",
                    0.7850,
                    "Support Escalations",
                    "Pending",
                    "High Avg_Response_Hours across recent 90-day tickets.",
                ),
                (
                    now_iso,
                    "CTI-10014",
                    "Send one-click UPI AutoPay recovery link with INR 150 billing credit.",
                    "Medium",
                    0.5140,
                    "Billing Success",
                    "Retained",
                    "Resolved Payment_Failures_90D via AutoPay migration.",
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
    customer_segment: str | None = None,
    region: str | None = None,
    age_group: str | None = None,
    churned: str | None = None,
    search: str | None = None,
) -> tuple[str, list]:
    clause = " WHERE 1=1"
    params: list = []
    if customer_segment:
        clause += " AND Customer_Segment = ?"
        params.append(customer_segment)
    if region:
        clause += " AND Region = ?"
        params.append(region)
    if age_group:
        clause += " AND Age_Group = ?"
        params.append(age_group)
    if churned in ("Yes", "No"):
        clause += " AND Churned = ?"
        params.append(churned)
    if search:
        clause += " AND (Customer_ID LIKE ? OR Customer_Segment LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    return clause, params


def list_customers(
    limit: int = 25,
    offset: int = 0,
    customer_segment: str | None = None,
    region: str | None = None,
    age_group: str | None = None,
    churned: str | None = None,
    search: str | None = None,
    db_path: Path | None = None,
) -> list[dict]:
    """Query customer records with optional filters and offset pagination."""
    clause, params = _build_customer_filters(
        customer_segment=customer_segment,
        region=region,
        age_group=age_group,
        churned=churned,
        search=search,
    )
    query = f"SELECT * FROM customers{clause} ORDER BY Customer_ID ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def count_customers(
    customer_segment: str | None = None,
    region: str | None = None,
    age_group: str | None = None,
    churned: str | None = None,
    search: str | None = None,
    db_path: Path | None = None,
) -> int:
    """Count matching customer records for pagination UI."""
    clause, params = _build_customer_filters(
        customer_segment=customer_segment,
        region=region,
        age_group=age_group,
        churned=churned,
        search=search,
    )
    with _connect(db_path) as conn:
        return int(conn.execute(f"SELECT COUNT(*) FROM customers{clause}", params).fetchone()[0])


def get_customer(customer_id: str, db_path: Path | None = None) -> dict | None:
    """Fetch a single customer record by Customer_ID."""
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM customers WHERE Customer_ID = ?", (customer_id,)
        ).fetchone()
        return dict(row) if row else None


def log_prediction(payload: dict, result: dict, db_path: Path | None = None) -> int:
    """Persist prediction outcome and recommended actions for auditability."""
    with _connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO prediction_logs (
                created_at, Customer_ID, Customer_Segment, Region,
                churn_probability, risk_tier, recommended_actions
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                payload.get("Customer_ID") or "AD-HOC",
                payload.get("Customer_Segment"),
                payload.get("Region"),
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
