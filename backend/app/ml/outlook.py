"""Seven-day Kalimati price outlook: a price, an 80% range and rise/fall chances for each produce.

The models learn relative price moves from the 2013-2021 archive and from collected prices that have
left the six-month live window. They never see the prices inside it, so scoring on those is honest.
"""
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)

DAYS = 7
MOVE = .02  # a rise or fall is a change of more than 2%
SURE = .55  # below this chance the median move is the better point forecast
LAGS = (1, 2, 3, 4, 5, 6, 7, 10, 14, 21, 28)
PRICES = ["minimum", "maximum", "average"]


def load_archive(folder: Path) -> pd.DataFrame:
    frame = pd.concat(pd.read_csv(path) for path in sorted(folder.glob("part_*.csv"))).rename(columns=str.lower)
    return frame[frame["unit"].str.strip().str.lower() == "kg"][["commodity", "date", *PRICES]]


def features(prices: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """One row per observation using that day and earlier ones, plus the later moves (targets) by day ahead."""
    wide = prices.assign(date=pd.to_datetime(prices["date"])).pivot_table(
        index="date", columns="commodity", values=PRICES).asfreq("D")
    price = wide["average"].where(wide["average"] > 0)
    filled = price.ffill(limit=6)
    columns = {f"lag{k}": filled.shift(k) / price for k in LAGS}
    for window in (7, 28):
        rolling = filled.rolling(window, min_periods=window // 2)
        columns[f"mean{window}"], columns[f"std{window}"] = rolling.mean() / price, rolling.std() / price
    columns["flat"] = (filled.diff().abs() < 1e-9).astype(float).rolling(14, min_periods=7).mean()
    columns["spread"] = (wide["maximum"] - wide["minimum"]) / price
    columns["level"] = np.log(price)
    for k in (1, 7):  # how the whole market has moved
        move = (price / filled.shift(k)).clip(.5, 2).mean(axis=1)
        columns[f"market{k}"] = price.notna().mul(move, axis=0)
    columns["last"] = price
    targets = {day: price.shift(-day) / price - 1 for day in range(1, DAYS + 1)}

    def tall(parts):
        return pd.DataFrame({name: part.stack(future_stack=True) for name, part in parts.items()})

    table, moves = tall(columns), tall(targets)
    dates = table.index.get_level_values("date")
    table["weekday"] = dates.weekday
    table["sin"], table["cos"] = (wave(2 * np.pi * dates.dayofyear / 365) for wave in (np.sin, np.cos))
    keep = table["last"].notna() & table["lag7"].notna()
    return table[keep], moves[keep]


def _forecast(train: pd.DataFrame, move: pd.Series, rows: pd.DataFrame) -> pd.DataFrame:
    settings = {"learning_rate": .08, "max_iter": 120, "min_samples_leaf": 100, "random_state": 0}
    clipped = move.clip(-.4, .4)

    def fit(**loss):
        return HistGradientBoostingRegressor(**settings, **loss).fit(train, clipped).predict(rows)

    direction = np.where(move > MOVE, 1, np.where(move < -MOVE, -1, 0))
    fall, _, rise = HistGradientBoostingClassifier(**settings).fit(train, direction).predict_proba(rows).T
    change = np.where(np.maximum(rise, fall) > SURE, fit(loss="squared_error"), fit(loss="absolute_error"))
    low = np.minimum(fit(loss="quantile", quantile=.1), change)
    high = np.maximum(fit(loss="quantile", quantile=.9), change)
    return pd.DataFrame({"change": change, "low": low, "high": high, "rise": rise, "fall": fall}, index=rows.index)


def score(truth: pd.Series, guess: pd.DataFrame, last: pd.Series) -> dict:
    """Errors in Rs/kg for the forecast and for repeating the last price, and the share of prices inside the range."""
    error, unchanged = (guess["change"] - truth) * last, truth * last
    return {
        "n": len(truth),
        "mae": round(float(error.abs().mean()), 2), "mae_last": round(float(unchanged.abs().mean()), 2),
        "rmse": round(float((error ** 2).mean() ** .5), 2), "rmse_last": round(float((unchanged ** 2).mean() ** .5), 2),
        "inside": round(float(truth.between(guess["low"] - 1e-9, guess["high"] + 1e-9).mean()), 3),
    }


def build(archive: pd.DataFrame, live: pd.DataFrame) -> dict:
    """Forecast the seven days after the latest bulletin and score the same models on every past live day."""
    train, moves = features(archive)
    rows, actual = features(live)
    inputs = [name for name in rows if name != "last"]
    latest = rows.index.get_level_values("date").max()
    newest = rows.xs(latest, level="date")
    items = {name: {"last": round(float(price), 2), "days": []} for name, price in newest["last"].items()}
    accuracy = []
    forecasts = Parallel(n_jobs=4)(
        delayed(_forecast)(train.loc[known, inputs], moves.loc[known, day], rows[inputs])
        for day, known in moves.notna().items())
    for day, found in enumerate(forecasts, start=1):
        scored = actual[day].notna()
        accuracy.append({"day": day, **score(actual.loc[scored, day], found[scored], rows.loc[scored, "last"])})
        for name, row in found.xs(latest, level="date").iterrows():
            last_price = float(newest.loc[name, "last"])
            items[name]["days"].append({
                "date": (latest + timedelta(days=day)).date().isoformat(),
                **{key: round(last_price * (1 + float(row[column])), 2)
                   for key, column in (("price", "change"), ("low", "low"), ("high", "high"))},
            })
            if day == DAYS:
                items[name]["rise"], items[name]["fall"] = round(float(row["rise"]), 2), round(float(row["fall"]), 2)
    return {"data_through": latest.date().isoformat(), "accuracy": accuracy, "items": items}
