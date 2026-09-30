"""HR Agent — headcount, departments, staffing questions."""
from sqlalchemy import func
from sqlalchemy.orm import Session
from models import Employee

SYSTEM_PROMPT = (
    "You are the HR Agent inside RAE. You specialize in headcount, department structure, and "
    "staffing questions. Be concise. When given CONTEXT data, ground your answer in it."
)


def get_context(db: Session) -> str:
    total = db.query(func.count(Employee.id)).scalar() or 0
    by_dept = db.query(Employee.department, func.count(Employee.id)).group_by(Employee.department).all()
    dept_str = ", ".join(f"{d or 'unassigned'}={c}" for d, c in by_dept) or "no data"
    return f"CONTEXT — total_employees={total}, by_department=({dept_str})"
