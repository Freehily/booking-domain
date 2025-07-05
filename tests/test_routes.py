from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_get_businesses():
    response = client.get("/businesses")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_services():
    response = client.get("/businesses/1/services")
    assert response.status_code in (200, 404)


def test_get_availability():
    response = client.get("/availabilities?business_id=1")
    assert response.status_code in (200, 404)


def test_create_booking_conflict():
    payload = {
        "user_id": 1,
        "service_id": 1,
        "slot_id": 9999,
        "notes": "Test booking attempt"
    }
    response = client.post("/bookings", json=payload)
    assert response.status_code in (201, 409)
