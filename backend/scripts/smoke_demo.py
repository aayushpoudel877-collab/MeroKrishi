"""Exercise the built site, seeded prices, crop model and PostgreSQL via HTTP."""

import json
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000"


def request(path: str, data: dict | None = None, token: str | None = None) -> dict:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    payload = json.dumps(data).encode() if data is not None else None
    with urlopen(Request(BASE_URL + "/api/v1" + path, payload, headers), timeout=20) as reply:
        return json.load(reply)


def main() -> None:
    with urlopen(BASE_URL, timeout=10) as reply:
        html = reply.read()
        assert b'id="root"' in html and b'/assets/' in html
    assert request("/health/ready")["database"] == "connected"
    vegetables = request("/prices/vegetables")
    assert vegetables["total"] == 4
    assert sum(item["observation_count"] for item in vegetables["items"]) == 10734
    item = vegetables["items"][0]
    path = f"/prices/{quote(item['commodity'], safe='')}"
    assert request(path + "/history")["items"]
    try:
        request(path + "/forecast")
    except HTTPError as error:
        assert error.code == 409
    else:
        raise AssertionError("Expected stale source to require historical opt-in")
    forecast = request(path + "/forecast?historical=true")
    assert len(forecast["items"]) == 7
    assert forecast["data_is_current"] is False

    credentials = {"email": "smoke@example.com", "password": "smoke-only-passphrase"}
    request("/auth/register", {"full_name": "Demo Smoke Test", **credentials})
    token = request("/auth/login", credentials)["access_token"]
    inputs = {
        "nitrogen": 90, "phosphorus": 42, "potassium": 43, "temperature": 25.5,
        "humidity": 80, "ph": 6.5, "rainfall": 200,
    }
    result = request("/crop/recommendations", inputs, token)
    assert len(result["recommendations"]) == 3
    assert request("/history/recommendations", token=token)["items"][0]["id"] == result["id"]
    print("Demo smoke passed: frontend, PostgreSQL, seeded prices, forecasts, auth, crop and history")


if __name__ == "__main__":
    main()
