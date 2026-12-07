
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "Running"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_database_health():
    response = client.get("/db-health")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_redis_health():
    response = client.get("/redis-health")
    assert response.status_code == 200
    assert response.json()["redis"] == "connected"
