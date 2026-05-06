from __future__ import annotations


def test_health(client) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_route_calc(client) -> None:
    r = client.post(
        "/v1/calc/route",
        json={"origin": "JFK", "destination": "LHR", "cabin": "Y", "passengers": 2},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["co2_kg"] > 0
    assert body["methodology"] == "v6.0"
    assert body["passengers"] == 2


def test_route_unknown_airport_returns_problem(client) -> None:
    r = client.post(
        "/v1/calc/route",
        json={"origin": "ZZZ", "destination": "LHR", "cabin": "Y"},
    )
    assert r.status_code == 422
    body = r.json()
    assert body["code"] == "unknown_airport"


def test_route_rail_code_rejected(client) -> None:
    r = client.post(
        "/v1/calc/route",
        json={"origin": "XPG", "destination": "LHR", "cabin": "Y"},
    )
    assert r.status_code == 422
    assert r.json()["code"] == "rail_not_supported"


def test_charter_aircraft(client) -> None:
    r = client.post(
        "/v1/calc/charter/aircraft",
        json={"aircraft_iata": "333", "origin": "JFK", "destination": "LHR"},
    )
    assert r.status_code == 200
    assert r.json()["mode"] == "aircraft"


def test_charter_fuel(client) -> None:
    r = client.post(
        "/v1/calc/charter/fuel",
        json={"quantity": 1000, "unit": "kg", "fuel_type": "jet_a1"},
    )
    assert r.status_code == 200
    assert r.json()["total_co2_kg"] == 3160.0


def test_batch(client) -> None:
    r = client.post(
        "/v1/calc/batch",
        json={
            "items": [
                {"row_id": 1, "origin": "JFK", "destination": "LHR", "cabin": "Y"},
                {"row_id": 2, "origin": "LHR", "destination": "DXB", "cabin": "C"},
                {"row_id": 3, "origin": "ZZZ", "destination": "LHR", "cabin": "Y"},
            ]
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["flights_with_errors"] == 1
    assert body["total_co2_kg"] > 0


def test_async_jobs_501(client) -> None:
    r = client.get("/v1/calc/jobs/x")
    assert r.status_code == 501


def test_reference_airports(client) -> None:
    r = client.get("/v1/reference/airports?q=lon")
    assert r.status_code == 200
    iatas = {a["iata"] for a in r.json()}
    assert "LHR" in iatas


def test_transition_recalculate(client) -> None:
    r = client.post(
        "/v1/transition/recalculate",
        json={
            "flights": [
                {"origin": "JFK", "destination": "LHR", "cabin": "Y"},
                {"origin": "LHR", "destination": "DXB", "cabin": "C"},
            ]
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["flights_evaluated"] >= 1
    assert "total_co2_v5_kg" in body
