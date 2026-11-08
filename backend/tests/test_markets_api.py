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
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


def market_payload(code: str, name: str) -> dict[str, str]:
    return {
        "code": code,
        "name": name,
        "country_code": "US",
        "currency_code": "USD",
        "timezone": "America/New_York",
    }


def test_list_markets(client: TestClient) -> None:
    response = client.get("/api/v1/markets")

    assert response.status_code == 200
    assert response.json() == []


def test_create_market_and_list_markets(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/markets",
        json=market_payload("nyse", "New York Stock Exchange"),
    )

    assert create_response.status_code == 201
    created_market = create_response.json()
    assert created_market == {
        "id": 1,
        "code": "NYSE",
        "name": "New York Stock Exchange",
        "country_code": "US",
        "currency_code": "USD",
        "timezone": "America/New_York",
        "is_active": True,
    }

    list_response = client.get("/api/v1/markets")
    assert list_response.status_code == 200
    assert list_response.json() == [created_market]


def test_get_market_by_id(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/markets",
        json=market_payload("nasdaq", "Nasdaq"),
    )
    market_id = create_response.json()["id"]

    response = client.get(f"/api/v1/markets/{market_id}")

    assert response.status_code == 200
    assert response.json() == create_response.json()


def test_create_market_rejects_duplicate_code(client: TestClient) -> None:
    payload = market_payload("NYSE", "New York Stock Exchange")
    first_response = client.post("/api/v1/markets", json=payload)
    duplicate_response = client.post("/api/v1/markets", json=payload)

    assert first_response.status_code == 201
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "detail": "A market with this code already exists."
    }
