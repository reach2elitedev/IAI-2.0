"""
Background task definitions for long-running jobs: report generation,
document ingestion, bulk emails, scheduled analytics.

Wire this up to Celery + Redis, or RQ, depending on your infra:

    celery -A workers.tasks worker --loglevel=info
"""
# from celery import Celery
# celery_app = Celery("iai", broker="redis://localhost:6379/0")


# @celery_app.task
def generate_report(company_id: str, report_type: str) -> dict:
    # TODO: real report generation logic
    return {"company_id": company_id, "report_type": report_type, "status": "queued"}


# @celery_app.task
def ingest_documents_task(company_id: str, file_paths: list) -> dict:
    from rag.ingestion import ingest_documents

    count = ingest_documents(file_paths, company_id)
    return {"company_id": company_id, "chunks_ingested": count}


# @celery_app.task
def send_bulk_emails(company_id: str, recipients: list, subject: str, body: str) -> dict:
    from tools.email import send_email

    sent = 0
    for recipient in recipients:
        if send_email(to=recipient, subject=subject, body=body):
            sent += 1
    return {"company_id": company_id, "sent": sent, "total": len(recipients)}
