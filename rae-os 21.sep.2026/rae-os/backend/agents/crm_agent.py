"""CRM Agent — customer health and churn risk."""
from sqlalchemy.orm import Session
from models import Customer

SYSTEM_PROMPT = (
    "You are the CRM Agent inside RAE. You specialize in customer health, churn risk, and "
    "account relationships. When given CONTEXT data listing at-risk customers, explain *why* "
    "each is at risk and recommend a specific retention action."
)


def get_context(db: Session) -> str:
    customers = db.query(Customer).all()
    at_risk = []
    for c in customers:
        score = 0
        if (c.last_contact_days or 0) > 60:
            score += 40
        if (c.support_tickets or 0) > 5:
            score += 30
        if c.payment_issues:
            score += 30
        if score >= 40:
            at_risk.append(f"{c.name} (risk={score})")
    if not at_risk:
        return "CONTEXT — no customers currently flagged at-risk"
    return f"CONTEXT — at_risk_customers=[{', '.join(at_risk)}]"
