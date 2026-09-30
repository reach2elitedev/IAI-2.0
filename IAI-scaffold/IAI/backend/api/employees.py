"""
Employee data endpoints - attendance, leave, records.
Access is filtered by role in security/permissions.py.
"""
from fastapi import APIRouter, Depends

from security.permissions import require_role

router = APIRouter()


@router.get("/")
def list_employees():
    # TODO: scope results to caller's permitted department/company
    return {"message": "List employees visible to the current user"}


@router.get("/{employee_id}", dependencies=[Depends(require_role("hr", "manager", "admin", "founder"))])
def get_employee(employee_id: str):
    # TODO: fetch from database/models/employee.py with permission scoping
    return {"employee_id": employee_id}
