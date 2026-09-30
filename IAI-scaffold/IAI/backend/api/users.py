"""
User management endpoints (CEO/Founder, Manager, Employee, Admin roles).
"""
from fastapi import APIRouter, Depends

from security.permissions import require_role

router = APIRouter()


@router.get("/me")
def get_current_user():
    # TODO: pull user from validated JWT dependency
    return {"message": "Return the authenticated user's profile"}


@router.get("/", dependencies=[Depends(require_role("admin", "founder"))])
def list_users():
    # TODO: query database/models/user.py
    return {"message": "List users - admin/founder only"}
