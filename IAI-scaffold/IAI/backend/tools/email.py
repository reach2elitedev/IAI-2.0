"""
Email sending tool. Wire up to SMTP / SendGrid / SES.
"""
from typing import Optional


def send_email(to: str, subject: str, body: str, cc: Optional[str] = None) -> bool:
    # TODO: integrate real email provider
    print(f"[email stub] To: {to} | Subject: {subject}")
    return True
