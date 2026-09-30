"""
CRM tool - lead search/creation, customer lookup.
Wire up to your CRM (HubSpot, Salesforce, or an internal table).
"""
from typing import Any, Dict, List


def search_leads(company_id: str) -> List[Dict[str, Any]]:
    # TODO: real CRM query, scoped by company_id
    return []


def create_lead(company_id: str, name: str, email: str, source: str) -> Dict[str, Any]:
    # TODO: insert into CRM/database
    return {"company_id": company_id, "name": name, "email": email, "source": source, "status": "created"}
