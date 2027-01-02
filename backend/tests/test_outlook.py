from datetime import date, timedelta

import numpy as np
import pandas as pd

from app.ml.outlook import build, features, score


def market(start, days, produce=8):
    rng = np.random.default_rng(1)
    rows = [{"commodity": f"p{n}", "date": start + timedelta(days=d), "average": 50 + n + 10 * np.sin(d / 6 + n) + rng.normal()}
            for n in range(produce) for d in range(days)]
    frame = pd.DataFrame(rows)
    return frame.assign(minimum=frame["average"] - 2, maximum=frame["average"] + 2)


def test_features_ignore_later_prices():
    prices = market(date(2026, 1, 1), 60)
    cut = pd.Timestamp("2026-02-10")
    later = pd.to_datetime(prices["date"]) > cut
    changed = prices.assign(**{name: prices[name].where(~later, prices[name] * 3) for name in ("minimum", "maximum", "average")})
    first, second = (features(frame)[0].loc[lambda table: table.index.get_level_values("date") <= cut]
                     for frame in (prices, changed))
    pd.testing.assert_frame_equal(first, second)


def test_score_reports_errors_in_rupees():
    guess = pd.DataFrame({"change": [.1, 0], "low": [0, -.1], "high": [.2, .1]})
    result = score(pd.Series([.2, -.4]), guess, pd.Series([100.0, 50.0]))
    assert result == {"n": 2, "mae": 15.0, "mae_last": 20.0, "rmse": 15.81, "rmse_last": 20.0, "inside": .5}


def test_outlook_learns_a_pattern_the_last_price_misses():
    live = market(date(2026, 1, 1), 60)
    outlook = build(market(date(2020, 1, 1), 400), live)
    assert outlook["data_through"] == "2026-03-01" and len(outlook["items"]) == 8
    for item in outlook["items"].values():
        assert [day["date"] for day in item["days"]] == [f"2026-03-0{n}" for n in range(2, 9)]
        assert all(day["low"] <= day["price"] <= day["high"] for day in item["days"])
        assert len({day["price"] for day in item["days"]}) > 1
    week = outlook["accuracy"][-1]
    assert week["day"] == 7 and week["n"] == 8 * (60 - 7 - 7)
    assert week["mae"] < week["mae_last"] / 2
