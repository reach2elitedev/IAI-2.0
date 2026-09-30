"""
Create all tables and seed a small demo dataset so the dashboard and agents
have real numbers to talk about on first run.

Usage: python init_db.py
"""
from datetime import datetime, timedelta

from database import Base, engine, SessionLocal
import models
from security import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()

if not db.query(models.Organization).first():
    org = models.Organization(name="Demo Org", plan="trial")
    db.add(org)
    db.commit()
    db.refresh(org)

    admin = models.User(
        organization_id=org.id,
        email="admin@demo.com",
        hashed_password=hash_password("admin123"),
        role="admin",
        full_name="Demo Admin",
    )
    db.add(admin)

    db.add_all([
        models.Customer(organization_id=org.id, name="Acme Manufacturing", last_contact_days=75, support_tickets=7, payment_issues=True),
        models.Customer(organization_id=org.id, name="Bolt Logistics", last_contact_days=10, support_tickets=1, payment_issues=False),
        models.Customer(organization_id=org.id, name="Crane Industrial", last_contact_days=65, support_tickets=2, payment_issues=False),
    ])

    db.add_all([
        models.Lead(organization_id=org.id, name="John Doe", company="Delta Corp", score=82, status="converted"),
        models.Lead(organization_id=org.id, name="Jane Roe", company="Echo Ltd", score=55, status="contacted"),
        models.Lead(organization_id=org.id, name="Sam Lee", company="Foxtrot Inc", score=30, status="new"),
        models.Lead(organization_id=org.id, name="Ana Ruiz", company="Gamma Co", score=90, status="converted"),
    ])

    db.add_all([
        models.Employee(organization_id=org.id, name="Alex Kim", department="Sales", role="Account Exec"),
        models.Employee(organization_id=org.id, name="Priya Nair", department="Finance", role="Controller"),
        models.Employee(organization_id=org.id, name="Tom Baker", department="Operations", role="Plant Manager"),
    ])

    db.add_all([
        models.Invoice(organization_id=org.id, amount=12500, status="paid", due_date=datetime.utcnow() - timedelta(days=10)),
        models.Invoice(organization_id=org.id, amount=8600, status="overdue", due_date=datetime.utcnow() - timedelta(days=5)),
        models.Invoice(organization_id=org.id, amount=4300, status="pending", due_date=datetime.utcnow() + timedelta(days=14)),
    ])

    db.commit()
    print("Seeded demo data. Login with admin@demo.com / admin123")
else:
    print("Data already present — skipped seeding.")

db.close()
print("Tables ready.")
