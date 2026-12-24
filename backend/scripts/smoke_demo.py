"""Exercise the built site, seeded prices, crop model and PostgreSQL via HTTP."""

import argparse
import json
from datetime import date, timedelta
from decimal import Decimal
from time import sleep
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000"
ARCHIVE_END = "2021-05-13"
ARCHIVE_SERIES = {"Tomato Big(Nepali)", "Onion Dry (Indian)", "Carrot(Local)", "Cabbage(Local)"}


def request(path: str, data: dict | None = None, token: str | None = None) -> dict:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    payload = json.dumps(data).encode() if data is not None else None
    with urlopen(Request(BASE_URL + "/api/v1" + path, payload, headers), timeout=20) as reply:
        return json.load(reply)


def expect_error(code: int, path: str, data: dict | None = None, token: str | None = None) -> None:
    try:
        request(path, data, token)
    except HTTPError as error:
        with error:
            assert error.code == code, (path, error.code, error.read())
    else:
        raise AssertionError(f"Expected HTTP {code} from {path}")


def main(*, after_restart: bool) -> None:
    with urlopen(BASE_URL, timeout=10) as reply:
        html = reply.read()
        assert b'id="root"' in html and b'/assets/' in html
    assert request("/health/ready")["database"] == "connected"
    # The server loads the current prices in the background just after it starts, so wait for them.
    for _ in range(60):
        vegetables = request("/prices/vegetables")
        current = [item for item in vegetables["items"] if item["last_observed_on"] > ARCHIVE_END]
        if current:
            break
        sleep(1)
    # The live bulletin extends these four archive series, so the archive is checked by date.
    archived = [item for item in vegetables["items"] if item["commodity"] in ARCHIVE_SERIES]
    assert len(archived) == 4
    archive_total = 0
    if current:
        latest = max(item["last_observed_on"] for item in current)
        bulletin = request("/prices/daily?" + urlencode({"day": latest}))
        assert bulletin["day"] == latest and bulletin["items"]
        assert all(row["source"] == "Kalimati Market Committee" for row in bulletin["items"])
        print(f"Verified official bulletin for {latest}: {len(bulletin['items'])} per-kg observations")
    for item in archived:
        path = f"/prices/{quote(item['commodity'], safe='')}"
        series = {"grade": item["grade"], "market": item["market"]}
        archive = request(path + "/history?" + urlencode({**series, "end_date": ARCHIVE_END, "limit": 2}))
        last = archive["items"][0]
        assert len(archive["items"]) == 2
        assert last["observed_on"] <= ARCHIVE_END
        assert archive["items"][1]["observed_on"] < last["observed_on"]
        archive_total += archive["total"]

        query = urlencode(series)
        if item["last_observed_on"] <= ARCHIVE_END:
            expect_error(409, path + "/forecast?" + query)
            forecast = request(path + "/forecast?" + query + "&historical=true")
            assert forecast["data_is_current"] is False
            assert forecast["forecast_as_of"] == last["observed_on"]
            expected = Decimal(last["average_price"])
        else:
            # Produce out of season for a few days lags the bulletin, and the API then
            # refuses a forecast that starts in the past, so ask in historical mode.
            forecast = request(path + "/forecast?" + query + "&historical=true")
            assert forecast["forecast_as_of"] >= item["last_observed_on"]
            expected = None  # a refresh may add a newer price between requests
        assert len(forecast["items"]) == 7
        cutoff = date.fromisoformat(forecast["forecast_as_of"])
        for offset, point in enumerate(forecast["items"], start=1):
            assert date.fromisoformat(point["forecast_date"]) == cutoff + timedelta(days=offset)
            if expected is not None:
                assert Decimal(point["predicted_price_npr_per_kg"]) == expected
    assert archive_total == 10734

    credentials = {"email": "smoke@example.com", "password": "smoke-only-passphrase"}
    if not after_restart:
        request("/auth/register", {"full_name": "Demo Smoke Test", **credentials})
    token = request("/auth/login", credentials)["access_token"]
    inputs = {
        "nitrogen": 90, "phosphorus": 42, "potassium": 43, "temperature": 25.5,
        "humidity": 80, "ph": 6.5, "rainfall": 200,
    }
    crop_path = "/crop/recommendations"
    history_path = "/history/recommendations"
    expect_error(401, crop_path, inputs)
    expect_error(422, crop_path, {**inputs, "ph": 99}, token)
    if not after_restart:
        result = request(crop_path, inputs, token)
        assert len(result["recommendations"]) == 3
        scores = [entry["model_score"] for entry in result["recommendations"]]
        assert all(0 <= score <= 1 for score in scores)
        assert scores == sorted(scores, reverse=True)
        assert result["model_version"].startswith("crop-rf-")
    history = request(history_path, token=token)["items"]
    assert len(history) == 1
    assert history[0]["input"] == inputs
    if not after_restart:
        assert history[0]["id"] == result["id"]
        other = {"email": "smoke-other@example.com", "password": "other-smoke-passphrase"}
        request("/auth/register", {"full_name": "Other Smoke User", **other})
        other_token = request("/auth/login", other)["access_token"]
        assert request(history_path, token=other_token)["items"] == []
    print("Demo smoke passed: frontend, PostgreSQL, seeded prices, forecasts, auth, crop and history")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--after-restart", action="store_true")
    main(after_restart=parser.parse_args().after_restart)
