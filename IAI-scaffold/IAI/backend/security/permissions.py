"""
Role-based access control. This is the layer that makes the AI
"permission-aware" - agents must never retrieve data the caller
isn't allowed to see, just because it exists in the database.
"""
from typing import Any, Dict

from fastapi import Depends, HTTPException, Header

from security.auth import decode_token

# Which roles may use which agents. Extend as needed.
AGENT_ACCESS = {
    "founder": {"finance", "sales", "hr", "operations", "manufacturing"},
    "admin": {"finance", "sales", "hr", "operations", "manufacturing"},
    "manager": {"sales", "operations", "manufacturing"},
    "hr": {"hr"},
    "finance": {"finance"},
    "employee": set(),  # scoped to own data only via row-level filters, not full agents
}


def get_current_user_context(authorization: str = Header(default="")) -> Dict[str, Any]:
    """FastAPI dependency: decode the bearer token into a user context dict."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return {
        "user_id": payload.get("sub"),
        "role": payload.get("role"),
        "company_id": payload.get("company_id"),
    }


def require_role(*allowed_roles: str):
    """FastAPI dependency factory: raise 403 unless the user's role is allowed."""

    def _check(user_ctx: Dict[str, Any] = Depends(get_current_user_context)) -> Dict[str, Any]:
        if user_ctx.get("role") not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user_ctx

    return _check


def filter_by_permission(user_ctx: Dict[str, Any], agent_name: str) -> bool:
    """Used by the orchestrator to check whether a role may query a given agent."""
    role = user_ctx.get("role", "employee")
    return agent_name in AGENT_ACCESS.get(role, set())
