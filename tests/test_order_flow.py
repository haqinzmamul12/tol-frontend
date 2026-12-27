"""Tests for placing orders through the API."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.models import Base, get_db
from main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_place_order(client):
    response = client.post(
        "/api/v1/orders",
        json={
            "phone_number": "5551234567",
            "plan_type": "postpaid",
            "accessories": ["SIM", "charger"],
        },
    )

    assert response.status_code == 200
    assert response.history == []
    assert response.json()["status"] == "placed"
    assert response.json()["accessories"] == ["SIM", "charger"]

    orders_response = client.get("/api/v1/orders")
    assert orders_response.status_code == 200
    assert orders_response.history == []
    assert [order["id"] for order in orders_response.json()] == [response.json()["id"]]
