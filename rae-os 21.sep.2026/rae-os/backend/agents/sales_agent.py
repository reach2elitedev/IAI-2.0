"""Sales Agent — pipeline, conversion, and lead-quality questions."""
from sqlalchemy import func
from sqlalchemy.orm import Session
from models import Lead, Invoice

SYSTEM_PROMPT = (
    "You are the Sales Agent inside RAE, an executive AI system. You specialize in pipeline "
    "health, lead conversion, and revenue. Be specific and numbers-driven. When given CONTEXT "
    "data, ground your answer in it rather than guessing. Recommend one clear next action."
)


def get_context(db: Session) -> str:
    total_leads = db.query(func.count(Lead.id)).scalar() or 0
    converted = db.query(func.count(Lead.id)).filter(Lead.status == "converted").scalar() or 0
    revenue = db.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(Invoice.status == "paid").scalar() or 0
    rate = round((converted / total_leads) * 100, 2) if total_leads else 0
    return (
        f"CONTEXT — total_leads={total_leads}, converted_leads={converted}, "
        f"conversion_rate={rate}%, paid_revenue={revenue}"
    )
