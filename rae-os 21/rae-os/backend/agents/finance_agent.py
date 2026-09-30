"""Finance Agent — invoices, cash flow, overdue accounts."""
from sqlalchemy import func
from sqlalchemy.orm import Session
from models import Invoice

SYSTEM_PROMPT = (
    "You are the Finance Agent inside RAE. You specialize in invoices, cash flow, and payment "
    "risk. Be precise with figures. Flag anything overdue or high-risk explicitly. When given "
    "CONTEXT data, ground your answer in it rather than guessing."
)


def get_context(db: Session) -> str:
    paid = db.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(Invoice.status == "paid").scalar() or 0
    pending = db.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(Invoice.status == "pending").scalar() or 0
    overdue = db.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(Invoice.status == "overdue").scalar() or 0
    overdue_count = db.query(func.count(Invoice.id)).filter(Invoice.status == "overdue").scalar() or 0
    return (
        f"CONTEXT — paid={paid}, pending={pending}, overdue_amount={overdue}, "
        f"overdue_invoice_count={overdue_count}"
    )
