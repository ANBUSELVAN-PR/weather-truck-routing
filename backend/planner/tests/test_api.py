from django.test import Client


def test_health_endpoint():
    response = Client().get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_plan_rejects_missing_tomtom_key_before_external_calls():
    response = Client().post("/api/plan", data={
        "origin": "Dallas, TX",
        "destination": "Austin, TX",
        "departureTime": "2027-01-01T08:00:00-06:00",
        "loadWeightLb": 30000,
        "intervalMiles": 25,
    }, content_type="application/json")
    assert response.status_code in (400, 503)
