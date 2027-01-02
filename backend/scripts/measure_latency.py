"""Time the main requests against a running local server (target: about three seconds, NFR performance).

Registers a throwaway account, so point the server at a test database.
"""
import platform
from statistics import median
from time import perf_counter
from uuid import uuid4

from scripts.smoke_demo import request

RUNS = 30
SOIL = {"nitrogen": 90, "phosphorus": 42, "potassium": 43, "temperature": 25.5, "humidity": 80, "ph": 6.5, "rainfall": 200}


def main() -> None:
    account = {"email": f"latency-{uuid4().hex}@example.com", "password": uuid4().hex}
    request("/auth/register", {"full_name": "Latency Check", **account})
    token = request("/auth/login", account)["access_token"]
    latest = request("/prices/daily?day=2000-01-01")["latest"]
    checks = {
        "Crop recommendation": ("/crop/recommendations", SOIL, token),
        "Next-day and seven-day forecasts": ("/prices/predictions", None, None),
        "Daily market table": (f"/prices/daily?day={latest}", None, None),
        "Recommendation history": ("/history/recommendations", None, token),
    }
    print(f"{platform.platform()} · {platform.processor()} · Python {platform.python_version()} · {RUNS} runs each\n")
    print("| Request | First (ms) | Median (ms) | Slowest (ms) |\n|---|---:|---:|---:|")
    slowest = 0
    for name, call in checks.items():
        times = []
        for _ in range(RUNS):
            start = perf_counter()
            request(*call)
            times.append((perf_counter() - start) * 1000)
        slowest = max(slowest, *times)
        print(f"| {name} | {times[0]:.0f} | {median(times):.0f} | {max(times):.0f} |")
    assert slowest < 3000, "A request took longer than the three-second target"


if __name__ == "__main__":
    main()
