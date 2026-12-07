"""Calendar used by the Kalimati market for observations and forecasts."""
from datetime import date, datetime, timedelta, timezone

NEPAL_TIME = timezone(timedelta(hours=5, minutes=45))


def market_today() -> date:
    return datetime.now(NEPAL_TIME).date()
