"""
Company (tenant) management endpoints.
Every request must be scoped to exactly one company/tenant.
"""
from fastapi import APIRouter, Depends

from security.permissions import require_role

router = APIRouter()


@router.get("/")
def list_companies():
    # TODO: super-admin only - list all tenants
    return {"message": "List companies"}


@router.get("/{company_id}")
def get_company(company_id: str):
    # TODO: enforce that caller belongs to this tenant
    return {"company_id": company_id}
