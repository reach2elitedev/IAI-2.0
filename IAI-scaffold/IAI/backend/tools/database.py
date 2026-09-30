"""
Database access tool. Every query MUST be scoped by company_id (tenant)
so one company's data can never leak into another's context.
"""
from typing import Any, Dict, List, Optional


def query(table: str, company_id: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """
    TODO: replace with a real SQLAlchemy/asyncpg query against PostgreSQL.
    Always include `WHERE company_id = :company_id` in the generated SQL.
    """
    if not company_id:
        raise ValueError("company_id is required for all database queries")

    # Placeholder empty result set
    return []
