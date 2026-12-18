"""Activity 9: Business rule engine converting churn predictions into retention actions."""

from __future__ import annotations

from src.config import settings


def classify_risk_tier(probability: float) -> str:
    """Map predicted churn probability into High, Medium, or Low risk tier."""
    if probability >= settings.high_risk_threshold:
        return "High"
    if probability >= settings.medium_risk_threshold:
        return "Medium"
    return "Low"


def _safe_float(val, default: float) -> float:
    if val in (None, ""):
        return default
    num = float(val)
    return default if num != num else num


def _safe_int(val, default: int) -> int:
    if val in (None, ""):
        return default
    return int(float(val))


def recommend_retention_actions(customer: dict, probability: float) -> dict:
    """Generate actionable, prioritised retention recommendations for CustomerTech India."""
    risk_tier = classify_risk_tier(probability)
    drivers: list[str] = []
    actions: list[str] = []

    segment = customer.get("Customer_Segment") or ""
    tenure = _safe_int(customer.get("Tenure_Months"), 0)
    tickets = _safe_int(customer.get("Support_Tickets_90D"), 0)
    resp_hrs = _safe_float(customer.get("Avg_Response_Hours"), 12.0)
    sat_score = _safe_float(customer.get("Satisfaction_Score"), 3.0)
    logins = _safe_int(customer.get("App_Logins_30D"), 10)
    recency = _safe_int(customer.get("Days_Since_Last_Purchase"), 15)
    discount_pct = _safe_float(customer.get("Discount_Usage_Pct"), 15.0)
    pay_fails = _safe_int(customer.get("Payment_Failures_90D"), 0)

    if sat_score <= 2.5:
        drivers.append(f"Low customer satisfaction score ({sat_score:.0f}/5)")
        actions.append("Assign senior Account Recovery callback within 24h with service credit.")

    if tickets >= 3 or resp_hrs >= 24.0:
        drivers.append(f"Support friction ({tickets} tickets, {resp_hrs:.1f}h avg response)")
        actions.append("Escalate open issues to priority Tier-2 Support queue under 4h SLA.")

    if pay_fails >= 1:
        drivers.append(f"Billing friction ({pay_fails} payment failure(s) in 90d)")
        actions.append("Send one-click UPI AutoPay recovery link with INR 150 billing credit.")

    if recency >= 30 or logins <= 5:
        drivers.append(f"Declining activity ({logins} logins/30d, {recency}d since purchase)")
        actions.append("Trigger guided feature re-engagement walkthrough and tailored bundle offer.")

    if tenure <= 6:
        drivers.append(f"Early lifecycle customer ({tenure} months tenure)")
        actions.append("Schedule 30-day Customer Success onboarding check-in to accelerate adoption.")

    if discount_pct >= 40.0 or segment == "Retail":
        drivers.append(f"Price sensitivity ({segment} segment, {discount_pct:.0f}% discount share)")
        actions.append("Offer 15% annual-plan loyalty lock-in discount to stabilise retention.")

    if not actions:
        if risk_tier == "Low":
            actions.append("Maintain standard engagement; invite to referral rewards programme.")
        else:
            actions.append("Send personalised feedback pulse check with 1-month add-on trial.")

    if not drivers:
        drivers.append("Healthy product usage, low support load, and stable satisfaction")

    return {
        "risk_tier": risk_tier,
        "risk_drivers": drivers,
        "recommended_actions": actions,
    }
