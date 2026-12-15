from datetime import date, timedelta

import numpy as np
import pandas as pd

from app.ml.daily_ml import accuracy, predict_all


def market(days=70, produce=12):
    rng = np.random.default_rng(1)
    start = date(2026, 9, 1)
    return pd.DataFrame([
        {"commodity": f"p{n}", "date": start + timedelta(days=d), "price": 50 + n + 10 * np.sin(d / 6 + n) + rng.normal()}
        for n in range(produce) for d in range(days)
    ])


def test_walk_forward_never_sees_the_future():
    prices = market()
    last_day = prices["date"].max()
    table = predict_all(prices, last_day + timedelta(days=1))
    upcoming = table[table["actual"].isna()]
    assert len(upcoming) == 12 and (upcoming["date"] == pd.Timestamp(last_day + timedelta(days=1))).all()
    assert table["actual"].notna().sum() > 12 * 30  # every day after the warm-up and first training week

    # Raise every price in the final week: predictions for earlier weeks must not move.
    cut = pd.Timestamp(last_day - timedelta(days=last_day.weekday()))
    changed = prices.assign(price=np.where(pd.to_datetime(prices["date"]) >= cut, prices["price"] * 3, prices["price"]))
    again = predict_all(changed, last_day + timedelta(days=1))
    for model in ("gbm", "nn"):
        before = table[(table["date"] < cut) & table["actual"].notna()].set_index(["commodity", "date"])[model]
        after = again.set_index(["commodity", "date"])[model].loc[before.index]
        assert np.allclose(before, after)


def test_accuracy_reports_each_model():
    table = predict_all(market(), date(2026, 11, 10))
    result = accuracy(table)
    assert result["days"] > 30 and result["mae_ml"] > 0
    assert {"mae_gbm", "mae_nn", "mae_baseline"} <= result.keys() and result["model"] in {"gbm", "nn"}
