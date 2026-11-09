from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from equitylens.core.config import settings
from equitylens.models.document import Document

PDF_CONTENT = b"%PDF-1.7\nTest PDF content\n%%EOF"


@pytest.fixture
def storage_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    directory = tmp_path / "storage"
    monkeypatch.setattr(settings, "STORAGE_DIR", directory)
    return directory


def create_company(client: TestClient) -> int:
    market_response = client.post(
        "/api/v1/markets",
        json={
            "code": "NYSE",
            "name": "New York Stock Exchange",
            "country_code": "US",
            "currency_code": "USD",
            "timezone": "America/New_York",
        },
    )
    assert market_response.status_code == 201

    company_response = client.post(
        "/api/v1/companies",
        json={
            "market_id": market_response.json()["id"],
            "symbol": "ACME",
            "name": "Acme Corporation",
        },
    )
    assert company_response.status_code == 201
    return company_response.json()["id"]


def upload_document(
    client: TestClient,
    company_id: int,
    *,
    document_type: str = "annual_report",
    title: str = "Annual Report",
    filename: str = "annual-report.pdf",
    content: bytes = PDF_CONTENT,
    financial_period_id: int | None = None,
):
    data = {
        "document_type": document_type,
        "title": title,
    }
    if financial_period_id is not None:
        data["financial_period_id"] = str(financial_period_id)

    return client.post(
        f"/api/v1/companies/{company_id}/documents",
        data=data,
        files={"file": (filename, content, "application/pdf")},
    )


def test_upload_document_saves_file_and_metadata(
    client: TestClient,
    storage_dir: Path,
) -> None:
    company_id = create_company(client)

    response = upload_document(client, company_id)

    assert response.status_code == 201
    document = response.json()
    assert document["company_id"] == company_id
    assert document["financial_period_id"] is None
    assert document["document_type"] == "annual_report"
    assert document["title"] == "Annual Report"
    assert document["original_filename"] == "annual-report.pdf"
    assert document["mime_type"] == "application/pdf"
    assert document["file_size_bytes"] == len(PDF_CONTENT)
    assert document["sha256_hash"] is not None
    assert document["processing_status"] == "pending"
    assert (
        storage_dir / document["storage_path"]
    ).read_bytes() == PDF_CONTENT


def test_upload_document_rejects_unknown_company(
    client: TestClient,
    storage_dir: Path,
) -> None:
    response = upload_document(client, company_id=999)

    assert response.status_code == 404
    assert response.json() == {"detail": "Company not found."}
    assert not (storage_dir / "uploads").exists()


@pytest.mark.parametrize(
    ("fields", "expected_detail"),
    [
        ({"document_type": "monthly_report"}, "Invalid document type."),
        ({"title": "   "}, "Title is required."),
    ],
)
def test_upload_document_validates_form_fields(
    client: TestClient,
    storage_dir: Path,
    fields: dict[str, str],
    expected_detail: str,
) -> None:
    company_id = create_company(client)

    response = upload_document(client, company_id, **fields)

    assert response.status_code == 422
    assert response.json() == {"detail": expected_detail}
    assert not (storage_dir / "uploads").exists()


def test_upload_document_rejects_long_filename(
    client: TestClient,
    storage_dir: Path,
) -> None:
    company_id = create_company(client)

    response = upload_document(client, company_id, filename=f"{'a' * 252}.pdf")

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Filename must not exceed 255 characters."
    }
    assert not (storage_dir / "uploads").exists()


def test_upload_document_rejects_period_from_another_company(
    client: TestClient,
    storage_dir: Path,
) -> None:
    company_id = create_company(client)
    other_company_id = create_company_for_other_market(client)
    period_response = client.post(
        f"/api/v1/companies/{other_company_id}/periods",
        json={
            "period_type": "annual",
            "fiscal_year": "2025",
            "period_label": "FY 2025",
            "start_date": "2025-01-01",
            "end_date": "2025-12-31",
            "filing_date": None,
        },
    )
    assert period_response.status_code == 201

    response = upload_document(
        client,
        company_id,
        financial_period_id=period_response.json()["id"],
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Financial period not found for this company."
    }
    assert not (storage_dir / "uploads").exists()


def create_company_for_other_market(client: TestClient) -> int:
    market_response = client.post(
        "/api/v1/markets",
        json={
            "code": "NASDAQ",
            "name": "Nasdaq",
            "country_code": "US",
            "currency_code": "USD",
            "timezone": "America/New_York",
        },
    )
    assert market_response.status_code == 201

    company_response = client.post(
        "/api/v1/companies",
        json={
            "market_id": market_response.json()["id"],
            "symbol": "OTHER",
            "name": "Other Corporation",
        },
    )
    assert company_response.status_code == 201
    return company_response.json()["id"]


@pytest.mark.parametrize(
    ("content", "expected_detail"),
    [
        (b"not a PDF", "The uploaded file is not a valid PDF."),
        (b"", "The uploaded file is empty."),
    ],
)
def test_upload_document_rejects_invalid_pdf(
    client: TestClient,
    storage_dir: Path,
    content: bytes,
    expected_detail: str,
) -> None:
    company_id = create_company(client)

    response = upload_document(client, company_id, content=content)

    assert response.status_code == 400
    assert response.json() == {"detail": expected_detail}
    assert list(storage_dir.rglob("*.pdf")) == []


def test_upload_document_rejects_duplicate_content_and_cleans_up(
    client: TestClient,
    storage_dir: Path,
) -> None:
    company_id = create_company(client)
    first_response = upload_document(client, company_id)
    duplicate_response = upload_document(client, company_id)

    assert first_response.status_code == 201
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "detail": "This document has already been uploaded for this company."
    }
    assert len(list(storage_dir.rglob("*.pdf"))) == 1


@pytest.mark.usefixtures("storage_dir")
def test_list_company_documents_and_missing_company(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    upload_response = upload_document(client, company_id)

    response = client.get(f"/api/v1/companies/{company_id}/documents")
    missing_response = client.get("/api/v1/companies/999/documents")

    assert response.status_code == 200
    assert response.json() == [upload_response.json()]
    assert missing_response.status_code == 404
    assert missing_response.json() == {"detail": "Company not found."}


@pytest.mark.usefixtures("storage_dir")
def test_download_document_returns_pdf_and_not_found_cases(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    upload_response = upload_document(client, company_id)
    document_id = upload_response.json()["id"]

    response = client.get(f"/api/v1/documents/{document_id}/download")
    missing_document_response = client.get(
        "/api/v1/documents/999/download"
    )

    assert response.status_code == 200
    assert response.content == PDF_CONTENT
    assert response.headers["content-type"] == "application/pdf"
    assert response.headers["content-disposition"].endswith(
        'filename="annual-report.pdf"'
    )
    assert missing_document_response.status_code == 404
    assert missing_document_response.json() == {
        "detail": "Document not found."
    }


@pytest.mark.usefixtures("storage_dir")
def test_download_document_rejects_missing_file_and_unsafe_path(
    client: TestClient,
    db_session,
) -> None:
    company_id = create_company(client)
    missing_file = Document(
        company_id=company_id,
        document_type="annual_report",
        title="Missing file",
        original_filename="missing.pdf",
        storage_path="uploads/missing.pdf",
        mime_type="application/pdf",
        file_size_bytes=1,
        sha256_hash="missing",
        processing_status="pending",
    )
    unsafe_path = Document(
        company_id=company_id,
        document_type="annual_report",
        title="Unsafe path",
        original_filename="unsafe.pdf",
        storage_path="../../outside.pdf",
        mime_type="application/pdf",
        file_size_bytes=1,
        sha256_hash="unsafe",
        processing_status="pending",
    )
    db_session.add_all([missing_file, unsafe_path])
    db_session.commit()

    missing_file_response = client.get(
        f"/api/v1/documents/{missing_file.id}/download"
    )
    unsafe_path_response = client.get(
        f"/api/v1/documents/{unsafe_path.id}/download"
    )

    assert missing_file_response.status_code == 404
    assert missing_file_response.json() == {
        "detail": "Document file not found in storage."
    }
    assert unsafe_path_response.status_code == 400
    assert unsafe_path_response.json() == {
        "detail": "Invalid document storage path."
    }
