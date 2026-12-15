"""Next-market-day price predictions from gradient boosting and a small neural network.

Both models learn the relative change to the next price from the previous seven market-day
prices of every produce together. Past days are predicted walk-forward: each week is predicted by
models trained only on rows dated before that week, so no day sees its own or later prices. The model with the lower walk-forward
error becomes the headline prediction.
"""
from datetime import date, timedelta

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

LAGS = 7
MIN_TRAIN_ROWS = 300
WARMUP_DAYS = 21
FEATURES = [f"lag{k}" for k in range(2, LAGS + 1)] + ["mean7", "std7", "gap", "weekday"]

# Filled by app.services.market_sync; read by the prices API.
PREDICTIONS: dict = {}


def features(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per observation, described by the previous LAGS prices relative to the last one."""
    frame = frame.sort_values(["commodity", "date"]).reset_index(drop=True)
    prices = frame.groupby("commodity")["price"]
    previous = pd.concat([prices.shift(k) for k in range(1, LAGS + 1)], axis=1)
    last = previous.iloc[:, 0]
    out = frame.assign(
        last=last,
        **{f"lag{k}": previous.iloc[:, k - 1] / last for k in range(2, LAGS + 1)},
        mean7=previous.mean(axis=1) / last,
        std7=previous.std(axis=1) / last,
        gap=(frame["date"] - frame.groupby("commodity")["date"].shift(1)).dt.days,
        weekday=frame["date"].dt.weekday,
        target=frame["price"] / last - 1,
    )
    out = out.dropna(subset=[f"lag{LAGS}"])
    return out[np.isfinite(out[FEATURES]).all(axis=1) & (out["last"] > 0)]


def _models():
    return {
        # Absolute-error loss predicts the median move; most produce keeps its price from day to day.
        "gbm": HistGradientBoostingRegressor(
            loss="absolute_error", max_depth=4, learning_rate=.05, max_iter=200, random_state=0),
        "nn": make_pipeline(StandardScaler(), MLPRegressor(
            hidden_layer_sizes=(32, 16), alpha=.1, early_stopping=True, max_iter=300, random_state=0)),
    }


def _predict(train: pd.DataFrame, rows: pd.DataFrame) -> pd.DataFrame:
    # Capping at 10% keeps glut and shortage days from dominating the fit (it cut the network's error by a quarter).
    target = train["target"].clip(-.1, .1)
    out = rows[["commodity", "date", "price", "last"]].copy()
    for name, model in _models().items():
        change = model.fit(train[FEATURES], target).predict(rows[FEATURES])
        out[name] = rows["last"].to_numpy() * (1 + change)
    return out


def predict_all(prices: pd.DataFrame, next_day: date) -> pd.DataFrame:
    """prices: commodity, date, price. Returns walk-forward predictions plus one row per produce for next_day."""
    prices = prices.assign(date=pd.to_datetime(prices["date"]), price=prices["price"].astype(float))
    upcoming = prices.sort_values("date").groupby("commodity").tail(1)
    # Seasonal produce that has not traded for a week gets no next-day prediction.
    upcoming = upcoming[upcoming["date"] >= prices["date"].max() - timedelta(days=7)]
    upcoming = upcoming.assign(date=pd.Timestamp(next_day), price=np.nan)
    data = features(pd.concat([prices, upcoming], ignore_index=True))
    known = data[data["price"].notna()]
    blocks = []
    first = data["date"].min() + timedelta(days=WARMUP_DAYS)
    for start in pd.date_range(first - timedelta(days=first.weekday()), data["date"].max(), freq="W-MON"):
        train = known[known["date"] < start]
        rows = known[(known["date"] >= start) & (known["date"] < start + timedelta(days=7))]
        if len(train) >= MIN_TRAIN_ROWS and len(rows):
            blocks.append(_predict(train, rows))
    blocks.append(_predict(known, data[data["price"].isna()]))
    table = pd.concat(blocks, ignore_index=True).rename(columns={"price": "actual", "last": "baseline"})
    scored = table.dropna(subset=["actual"])
    best = min(("gbm", "nn"), key=lambda name: (scored[name] - scored["actual"]).abs().mean())
    return table.assign(ml=table[best], model=best)


def accuracy(table: pd.DataFrame) -> dict:
    scored = table.dropna(subset=["actual"])
    error = {name: float((scored[name] - scored["actual"]).abs().mean()) for name in ("ml", "gbm", "nn", "baseline")}
    return {"days": int(scored["date"].nunique()), "predictions": len(scored), "model": table["model"].iloc[0],
            **{f"mae_{name}": round(value, 2) for name, value in error.items()}}
