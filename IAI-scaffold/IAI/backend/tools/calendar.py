"""
Calendar integration tool - Google Calendar / Outlook.
"""
from typing import Any, Dict


def create_event(company_id: str, title: str, start_time: str, end_time: str) -> Dict[str, Any]:
    # TODO: integrate Google Calendar / Microsoft Graph API
    return {
        "company_id": company_id,
        "title": title,
        "start_time": start_time,
        "end_time": end_time,
        "status": "created",
    }
