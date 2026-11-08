from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from equitylens.core.config import settings
from equitylens.dependencies.database import get_db
from equitylens.models.company import Company
from equitylens.models.document import Document
from equitylens.models.financial_period import FinancialPeriod
from equitylens.schemas.document import DocumentResponse
from equitylens.services.document_storage import save_pdf

router = APIRouter(tags=["Documents"])

ALLOWED_DOCUMENT_TYPES = {
    "annual_report",
    "quarterly_report",
    "interim_report",
}


@router.post(
    "/companies/{company_id}/documents",
    response_model=DocumentResponse,
    status_code=201,
)
async def upload_company_document(
    company_id: int,
    document_type: str = Form(...),
    title: str = Form(...),
    financial_period_id: int | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    company = db.get(Company, company_id)

    if not company:
        raise HTTPException(status_code=404, detail="Company not found.")

    if document_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=422,
            detail="Invalid document type.",
        )

    title = title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title is required.")

    original_filename = Path(file.filename or "report.pdf").name

    if len(original_filename) > 255:
        raise HTTPException(
            status_code=422,
            detail="Filename must not exceed 255 characters.",
        )

    if financial_period_id is not None:
        period = db.get(FinancialPeriod, financial_period_id)

        if not period or period.company_id != company_id:
            raise HTTPException(
                status_code=404,
                detail="Financial period not found for this company.",
            )

    try:
        saved_file = await save_pdf(
            upload=file,
            company_id=company_id,
            storage_dir=settings.STORAGE_DIR,
            max_size_mb=settings.MAX_UPLOAD_SIZE_MB,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    physical_path = settings.STORAGE_DIR / saved_file["storage_path"]

    try:
        existing_document = db.scalar(
            select(Document).where(
                Document.company_id == company_id,
                Document.sha256_hash == saved_file["sha256_hash"],
            )
        )

        if existing_document:
            physical_path.unlink(missing_ok=True)
            raise HTTPException(
                status_code=409,
                detail="This document has already been uploaded for this company.",
            )

        document = Document(
            company_id=company_id,
            financial_period_id=financial_period_id,
            document_type=document_type,
            title=title,
            original_filename=original_filename,
            storage_path=saved_file["storage_path"],
            mime_type="application/pdf",
            file_size_bytes=saved_file["file_size_bytes"],
            sha256_hash=saved_file["sha256_hash"],
            processing_status="pending",
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    except HTTPException:
        raise
    except IntegrityError as exc:
        db.rollback()
        physical_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=409,
            detail="Could not save document metadata.",
        ) from exc
    except Exception:
        db.rollback()
        physical_path.unlink(missing_ok=True)
        raise