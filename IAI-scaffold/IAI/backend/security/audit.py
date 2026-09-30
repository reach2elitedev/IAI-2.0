"""
Audit logging: records who did what, when, via which agent, on which data.
Required for enterprise security/compliance.
"""
import datetime
from typing import Any, List, Optional


def log_action(
    user: Optional[str],
    action: str,
    agents: Optional[List[str]] = None,
    question: Optional[str] = None,
    **extra: Any,
) -> None:
    entry = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "user": user,
        "action": action,
        "agents": agents or [],
        "question": question,
        **extra,
    }
    # TODO: persist to an append-only audit_log table instead of stdout
    print(f"[audit] {entry}")
