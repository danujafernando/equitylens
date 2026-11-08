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


def create_market(client: TestClient, code: str = "NYSE") -> int:
    response = client.post(
        "/api/v1/markets",
        json={
            "code": code,
            "name": f"{code} Exchange",
            "country_code": "US",
            "currency_code": "USD",
            "timezone": "America/New_York",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def create_company(
    client: TestClient,
    market_id: int,
    symbol: str = "ACME",
    name: str = "Acme Corporation",
):
    return client.post(
        "/api/v1/companies",
        json={
            "market_id": market_id,
            "symbol": symbol,
            "name": name,
        },
    )


def test_create_company_normalizes_symbol_and_returns_company(
    client: TestClient,
) -> None:
    market_id = create_market(client)

    response = create_company(
        client,
        market_id,
        symbol=" acme ",
        name=" Acme Corporation ",
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "market_id": market_id,
        "symbol": "ACME",
        "name": "Acme Corporation",
        "is_active": True,
    }


def test_create_company_rejects_unknown_market(client: TestClient) -> None:
    response = create_company(client, market_id=999)

    assert response.status_code == 404
    assert response.json() == {"detail": "Market not found."}


def test_create_company_rejects_duplicate_symbol_in_market(
    client: TestClient,
) -> None:
    market_id = create_market(client)
    first_response = create_company(client, market_id)

    duplicate_response = create_company(
        client,
        market_id,
        symbol="acme",
        name="Another Acme",
    )

    assert first_response.status_code == 201
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "detail": "A company with this symbol already exists in this market."
    }


def test_same_symbol_can_be_created_in_another_market(
    client: TestClient,
) -> None:
    first_market_id = create_market(client, "NYSE")
    second_market_id = create_market(client, "NASDAQ")

    first_response = create_company(client, first_market_id)
    second_response = create_company(client, second_market_id)

    assert first_response.status_code == 201
    assert second_response.status_code == 201


def test_list_companies_supports_market_filter_and_pagination(
    client: TestClient,
) -> None:
    nyse_id = create_market(client, "NYSE")
    nasdaq_id = create_market(client, "NASDAQ")
    create_company(client, nyse_id, symbol="AAA", name="Alpha")
    create_company(client, nyse_id, symbol="BBB", name="Beta")
    create_company(client, nasdaq_id, symbol="CCC", name="Gamma")

    filtered_response = client.get(
        "/api/v1/companies",
        params={"market_id": nyse_id},
    )
    paginated_response = client.get(
        "/api/v1/companies",
        params={"market_id": nyse_id, "skip": 1, "limit": 1},
    )

    assert filtered_response.status_code == 200
    assert [company["symbol"] for company in filtered_response.json()] == [
        "AAA",
        "BBB",
    ]
    assert paginated_response.status_code == 200
    assert [company["symbol"] for company in paginated_response.json()] == [
        "BBB"
    ]


def test_list_companies_returns_empty_list(client: TestClient) -> None:
    response = client.get("/api/v1/companies")

    assert response.status_code == 200
    assert response.json() == []


def test_get_company_returns_company_and_404_for_missing_id(
    client: TestClient,
) -> None:
    market_id = create_market(client)
    created_response = create_company(client, market_id)
    company_id = created_response.json()["id"]

    response = client.get(f"/api/v1/companies/{company_id}")
    missing_response = client.get("/api/v1/companies/999")

    assert response.status_code == 200
    assert response.json() == created_response.json()
    assert missing_response.status_code == 404
    assert missing_response.json() == {"detail": "Company not found."}


def test_patch_company_updates_only_provided_fields(
    client: TestClient,
) -> None:
    market_id = create_market(client)
    company_response = create_company(client, market_id)
    company_id = company_response.json()["id"]

    response = client.patch(
        f"/api/v1/companies/{company_id}",
        json={"symbol": "new"},
    )

    assert response.status_code == 200
    assert response.json() == {
        **company_response.json(),
        "symbol": "NEW",
    }


def test_patch_company_rejects_missing_company_and_empty_update(
    client: TestClient,
) -> None:
    market_id = create_market(client)
    company_response = create_company(client, market_id)
    company_id = company_response.json()["id"]

    missing_response = client.patch(
        "/api/v1/companies/999",
        json={"name": "Not found"},
    )
    empty_response = client.patch(
        f"/api/v1/companies/{company_id}",
        json={},
    )

    assert missing_response.status_code == 404
    assert missing_response.json() == {"detail": "Company not found."}
    assert empty_response.status_code == 400
    assert empty_response.json() == {
        "detail": "No fields provided for update."
    }


def test_patch_company_rejects_null_fields(client: TestClient) -> None:
    market_id = create_market(client)
    company_response = create_company(client, market_id)
    company_id = company_response.json()["id"]

    response = client.patch(
        f"/api/v1/companies/{company_id}",
        json={"name": None},
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Update fields cannot be null."}


def test_patch_company_rejects_duplicate_symbol(client: TestClient) -> None:
    market_id = create_market(client)
    create_company(client, market_id, symbol="AAA", name="Alpha")
    second_response = create_company(
        client,
        market_id,
        symbol="BBB",
        name="Beta",
    )
    second_company_id = second_response.json()["id"]

    response = client.patch(
        f"/api/v1/companies/{second_company_id}",
        json={"symbol": "AAA"},
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "A company with this symbol already exists in this market."
    }
