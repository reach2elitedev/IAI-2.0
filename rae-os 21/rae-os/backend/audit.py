"""Every AI-driven or sensitive action gets logged here."""
from datetime import datetime
from sqlalchemy.orm import Session
from models import AuditLog


def create_audit_log(db: Session, user_id: int, action: str, resource: str, details: str = None):
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        details=details,
        timestamp=datetime.utcnow(),
    )
    db.add(log)
    db.commit()
