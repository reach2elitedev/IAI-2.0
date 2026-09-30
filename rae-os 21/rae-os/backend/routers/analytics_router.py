from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from auth import get_current_user
from models import Customer, Lead, Invoice, Employee, Conversation

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/executive")
def executive_analytics(db: Session = Depends(get_db), user=Depends(get_current_user)):
    total_customers = db.query(func.count(Customer.id)).scalar() or 0
    total_leads = db.query(func.count(Lead.id)).scalar() or 0
    converted_leads = db.query(func.count(Lead.id)).filter(Lead.status == "converted").scalar() or 0
    total_revenue = db.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(Invoice.status == "paid").scalar() or 0
    total_employees = db.query(func.count(Employee.id)).scalar() or 0
    ai_interactions = db.query(func.count(Conversation.id)).scalar() or 0

    conversion_rate = round((converted_leads / total_leads) * 100, 2) if total_leads else 0

    return {
        "customers": total_customers,
        "leads": total_leads,
        "converted_leads": converted_leads,
        "conversion_rate": conversion_rate,
        "revenue": float(total_revenue),
        "employees": total_employees,
        "ai_interactions": ai_interactions,
    }


@router.get("/sales")
def sales_analytics(db: Session = Depends(get_db), user=Depends(get_current_user)):
    leads = db.query(func.count(Lead.id)).scalar() or 0
    converted = db.query(func.count(Lead.id)).filter(Lead.status == "converted").scalar() or 0
    revenue = db.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(Invoice.status == "paid").scalar() or 0
    conversion_rate = (converted / leads) * 100 if leads else 0
    return {
        "total_leads": leads,
        "converted_leads": converted,
        "conversion_rate": round(conversion_rate, 2),
        "revenue": float(revenue),
    }


@router.get("/churn")
def churn_analysis(db: Session = Depends(get_db), user=Depends(get_current_user)):
    customers = db.query(Customer).all()
    high_risk = []
    for customer in customers:
        risk_score = 0
        if (customer.last_contact_days or 0) > 60:
            risk_score += 40
        if (customer.support_tickets or 0) > 5:
            risk_score += 30
        if customer.payment_issues:
            risk_score += 30

        if risk_score >= 70:
            risk = "HIGH"
        elif risk_score >= 40:
            risk = "MEDIUM"
        else:
            risk = "LOW"

        if risk != "LOW":
            high_risk.append({
                "customer_id": customer.id,
                "customer_name": customer.name,
                "risk_score": risk_score,
                "risk": risk,
            })

    return {"customers_at_risk": high_risk, "total_at_risk": len(high_risk)}
