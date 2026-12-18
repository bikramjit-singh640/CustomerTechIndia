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


def recommend_retention_actions(customer: dict, probability: float) -> dict:
    """Generate actionable, prioritised retention recommendations for CustomerTech India."""
    risk_tier = classify_risk_tier(probability)
    drivers: list[str] = []
    actions: list[str] = []

    contract = customer.get("contract_type") or ""
    tenure = int(customer.get("tenure_months") or 0)
    tickets = int(customer.get("support_tickets_90d") or 0)
    logins_raw = customer.get("avg_weekly_logins")
    logins = float(logins_raw) if logins_raw not in (None, "") else 5.0
    if logins != logins:  # NaN guard
        logins = 5.0
    days_inactive = int(customer.get("days_since_last_login") or 0)
    payment = customer.get("payment_method") or ""
    auto_renew = customer.get("auto_renewal") or "Yes"

    if contract == "Month-to-Month":
        drivers.append("Flexible Month-to-Month contract")
        actions.append("Offer 15% loyalty discount on upgrade to a 1-Year contract plan.")

    if tickets >= 3:
        drivers.append(f"Elevated support load ({tickets} tickets in 90d)")
        actions.append("Assign priority Tier-2 Account Specialist callback within 24 hours.")

    if days_inactive >= 20 or logins < 4.0:
        drivers.append(f"Low product engagement ({logins:.1f} logins/wk, {days_inactive}d inactive)")
        actions.append("Trigger personalised onboarding refresher and feature walkthrough email.")

    if payment == "Manual Invoice" or auto_renew == "No":
        drivers.append("Manual renewal / non-automated payment friction")
        actions.append("Provide INR 150 billing credit for enabling UPI AutoPay / Auto-Debit.")

    if tenure <= 6:
        drivers.append(f"Early lifecycle customer ({tenure} months tenure)")
        actions.append("Schedule 30-day Customer Success check-in to confirm value realisation.")

    if not actions:
        if risk_tier == "Low":
            actions.append("Maintain standard engagement; enrol in referral rewards programme.")
        else:
            actions.append("Send tailored feedback pulse survey with 1-month add-on trial.")

    if not drivers:
        drivers.append("Healthy engagement and stable contract profile")

    return {
        "risk_tier": risk_tier,
        "risk_drivers": drivers,
        "recommended_actions": actions,
    }
