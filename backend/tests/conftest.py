import pytest


@pytest.fixture(autouse=True)
def disable_live_market_worker(monkeypatch):
    """Unit and database tests own their records and never start a live import."""
    monkeypatch.setenv("MEROKRISHI_MARKET_SYNC", "0")
