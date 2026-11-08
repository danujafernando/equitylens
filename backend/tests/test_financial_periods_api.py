import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from equitylens.core.database import Base
from equitylens.dependencies.database import get_db
from equitylens.main import app


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(test_engine)
    test_session_local = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = test_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(test_engine)
        test_engine.dispose()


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


def financial_period_payload(
    *,
    period_type: str = "quarterly",
    fiscal_year: str = "2025",
    period_label: str = "Q1 2025",
    start_date: str = "2025-01-01",
    end_date: str = "2025-03-31",
    filing_date: str | None = "2025-04-15",
) -> dict[str, str | None]:
    return {
        "period_type": period_type,
        "fiscal_year": fiscal_year,
        "period_label": period_label,
        "start_date": start_date,
        "end_date": end_date,
        "filing_date": filing_date,
    }


def create_period(
    client: TestClient,
    company_id: int,
    payload: dict[str, str | None] | None = None,
):
    return client.post(
        f"/api/v1/companies/{company_id}/periods",
        json=payload or financial_period_payload(),
    )


def test_create_financial_period_returns_created_period(
    client: TestClient,
) -> None:
    company_id = create_company(client)

    response = create_period(client, company_id)

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "company_id": company_id,
        **financial_period_payload(),
    }


def test_create_financial_period_allows_missing_filing_date(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    payload = financial_period_payload(filing_date=None)

    response = create_period(client, company_id, payload)

    assert response.status_code == 201
    assert response.json()["filing_date"] is None


def test_create_financial_period_rejects_unknown_company(
    client: TestClient,
) -> None:
    response = create_period(client, company_id=999)

    assert response.status_code == 404
    assert response.json() == {"detail": "Company not found."}


def test_create_financial_period_validates_type_and_date_range(
    client: TestClient,
) -> None:
    company_id = create_company(client)

    invalid_type_response = create_period(
        client,
        company_id,
        financial_period_payload(period_type="monthly"),
    )
    invalid_dates_response = create_period(
        client,
        company_id,
        financial_period_payload(
            start_date="2025-03-31",
            end_date="2025-01-01",
        ),
    )

    assert invalid_type_response.status_code == 422
    assert invalid_dates_response.status_code == 422


def test_create_financial_period_rejects_duplicate(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    first_response = create_period(client, company_id)
    duplicate_response = create_period(client, company_id)

    assert first_response.status_code == 201
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "detail": "This financial period already exists."
    }


def test_list_financial_periods_filters_orders_and_paginates(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    create_period(
        client,
        company_id,
        financial_period_payload(
            period_type="annual",
            fiscal_year="2024",
            period_label="FY 2024",
            start_date="2024-01-01",
            end_date="2024-12-31",
            filing_date="2025-02-01",
        ),
    )
    create_period(client, company_id)
    create_period(
        client,
        company_id,
        financial_period_payload(
            period_type="quarterly",
            fiscal_year="2025",
            period_label="Q2 2025",
            start_date="2025-04-01",
            end_date="2025-06-30",
            filing_date="2025-07-15",
        ),
    )

    list_response = client.get(
        f"/api/v1/companies/{company_id}/periods",
    )
    filtered_response = client.get(
        f"/api/v1/companies/{company_id}/periods",
        params={"period_type": "quarterly"},
    )
    paginated_response = client.get(
        f"/api/v1/companies/{company_id}/periods",
        params={"skip": 1, "limit": 1},
    )

    assert list_response.status_code == 200
    assert [
        period["period_label"] for period in list_response.json()
    ] == ["Q2 2025", "Q1 2025", "FY 2024"]
    assert filtered_response.status_code == 200
    assert [
        period["period_label"] for period in filtered_response.json()
    ] == ["Q2 2025", "Q1 2025"]
    assert paginated_response.status_code == 200
    assert [
        period["period_label"] for period in paginated_response.json()
    ] == ["Q1 2025"]


def test_list_financial_periods_rejects_missing_company_and_bad_filter(
    client: TestClient,
) -> None:
    company_id = create_company(client)

    missing_response = client.get(
        "/api/v1/companies/999/periods",
    )
    invalid_filter_response = client.get(
        f"/api/v1/companies/{company_id}/periods",
        params={"period_type": "monthly"},
    )

    assert missing_response.status_code == 404
    assert missing_response.json() == {"detail": "Company not found."}
    assert invalid_filter_response.status_code == 422


def test_get_financial_period_returns_period_and_404_for_missing_id(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    created_response = create_period(client, company_id)
    period_id = created_response.json()["id"]

    response = client.get(f"/api/v1/periods/{period_id}")
    missing_response = client.get("/api/v1/periods/999")

    assert response.status_code == 200
    assert response.json() == created_response.json()
    assert missing_response.status_code == 404
    assert missing_response.json() == {
        "detail": "Financial period not found."
    }


def test_patch_financial_period_updates_fields_and_allows_clearing_filing_date(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    created_response = create_period(client, company_id)
    period_id = created_response.json()["id"]

    response = client.patch(
        f"/api/v1/periods/{period_id}",
        json={
            "period_label": "First Quarter 2025",
            "filing_date": None,
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        **created_response.json(),
        "period_label": "First Quarter 2025",
        "filing_date": None,
    }


def test_patch_financial_period_rejects_missing_id_and_empty_body(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    created_response = create_period(client, company_id)
    period_id = created_response.json()["id"]

    missing_response = client.patch(
        "/api/v1/periods/999",
        json={"period_label": "New label"},
    )
    empty_response = client.patch(
        f"/api/v1/periods/{period_id}",
        json={},
    )

    assert missing_response.status_code == 404
    assert missing_response.json() == {
        "detail": "Financial period not found."
    }
    assert empty_response.status_code == 400
    assert empty_response.json() == {
        "detail": "No fields provided for update."
    }


@pytest.mark.parametrize(
    ("changes", "expected_detail"),
    [
        ({"period_label": None}, "period_label cannot be null."),
        (
            {"start_date": "2025-04-01"},
            "End date cannot be before start date.",
        ),
    ],
)
def test_patch_financial_period_rejects_invalid_updates(
    client: TestClient,
    changes: dict[str, str | None],
    expected_detail: str,
) -> None:
    company_id = create_company(client)
    created_response = create_period(client, company_id)
    period_id = created_response.json()["id"]

    response = client.patch(
        f"/api/v1/periods/{period_id}",
        json=changes,
    )

    assert response.status_code == 422
    assert response.json() == {"detail": expected_detail}


def test_patch_financial_period_rejects_duplicate_period(
    client: TestClient,
) -> None:
    company_id = create_company(client)
    first_response = create_period(client, company_id)
    second_response = create_period(
        client,
        company_id,
        financial_period_payload(
            period_type="quarterly",
            fiscal_year="2025",
            period_label="Q2 2025",
            start_date="2025-04-01",
            end_date="2025-06-30",
            filing_date="2025-07-15",
        ),
    )
    second_period_id = second_response.json()["id"]

    response = client.patch(
        f"/api/v1/periods/{second_period_id}",
        json={
            "start_date": first_response.json()["start_date"],
            "end_date": first_response.json()["end_date"],
        },
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "This financial period already exists."
    }
