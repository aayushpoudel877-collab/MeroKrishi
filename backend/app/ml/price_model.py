"""Leakage-aware Kalimati vegetable price forecasting."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

LAG_PERIODS = (1, 2, 3, 7, 14)
ROLLING_WINDOWS = (3, 7, 14)
FEATURE_COLUMNS = [
    "lag_1",
    "lag_2",
    "lag_3",
    "lag_7",
    "lag_14",
    "rolling_mean_3",
    "rolling_mean_7",
    "rolling_mean_14",
    "day_of_week",
    "month",
    "day_of_year",
    "days_since_previous",
]
MIN_HISTORY = 30
MAX_FORECAST_HORIZON = 7


@dataclass
class PriceTrainingResult:
    model: Any
    metrics: dict[str, Any]


class PreviousObservationBaselineRegressor:
    """Persistence baseline that predicts the latest observed price."""

    def predict(self, features: pd.DataFrame) -> np.ndarray:
        return features["lag_1"].to_numpy(dtype=float)


def _check_series(series: pd.DataFrame) -> pd.DataFrame:
    required = {"date", "price_npr_per_kg"}
    missing = required - set(series.columns)
    if missing:
        raise ValueError(f"Price series is missing columns: {sorted(missing)}")
    data = series.loc[:, ["date", "price_npr_per_kg"]].copy()
    data["date"] = pd.to_datetime(data["date"], errors="raise").dt.normalize()
    data["price_npr_per_kg"] = pd.to_numeric(data["price_npr_per_kg"], errors="raise")
    if data.isna().any().any() or not np.isfinite(data["price_npr_per_kg"]).all():
        raise ValueError("Price series contains missing or non-finite values")
    if (data["price_npr_per_kg"] < 0).any():
        raise ValueError("Prices cannot be negative")
    data = data.sort_values("date").reset_index(drop=True)
    if data["date"].duplicated().any():
        raise ValueError("Price series contains duplicate dates")
    if len(data) < MIN_HISTORY:
        raise ValueError(f"At least {MIN_HISTORY} observations are required")
    return data


def _make_features(history: pd.DataFrame, target_date: pd.Timestamp) -> dict[str, float]:
    values = history["price_npr_per_kg"].to_numpy(dtype=float)
    if len(values) < max(LAG_PERIODS):
        raise ValueError("At least 14 previous observations are required")
    previous_date = pd.Timestamp(history.iloc[-1]["date"])
    return {
        "lag_1": float(values[-1]),
        "lag_2": float(values[-2]),
        "lag_3": float(values[-3]),
        "lag_7": float(values[-7]),
        "lag_14": float(values[-14]),
        "rolling_mean_3": float(np.mean(values[-3:])),
        "rolling_mean_7": float(np.mean(values[-7:])),
        "rolling_mean_14": float(np.mean(values[-14:])),
        "day_of_week": float(target_date.dayofweek),
        "month": float(target_date.month),
        "day_of_year": float(target_date.dayofyear),
        "days_since_previous": float(max(1, (target_date - previous_date).days)),
    }


def build_price_features(series: pd.DataFrame) -> pd.DataFrame:
    """Build lagged features; every feature uses observations before its target date."""
    data = _check_series(series)
    rows: list[dict[str, float | pd.Timestamp]] = []
    for index in range(max(LAG_PERIODS), len(data)):
        history = data.iloc[:index]
        target_date = pd.Timestamp(data.iloc[index]["date"])
        features = _make_features(history, target_date)
        features["date"] = target_date
        features["target_price"] = float(data.iloc[index]["price_npr_per_kg"])
        rows.append(features)
    return pd.DataFrame(rows)


def _regression_metrics(actual: pd.Series, predicted: np.ndarray) -> dict[str, float]:
    return {
        "mae_npr_per_kg": float(mean_absolute_error(actual, predicted)),
        "rmse_npr_per_kg": float(np.sqrt(mean_squared_error(actual, predicted))),
    }


def evaluate_persistence_horizons(
    series: pd.DataFrame, test_start: pd.Timestamp
) -> dict[str, dict[str, float | int | None]]:
    """Evaluate the serving baseline at exact calendar horizons in the held-out period."""
    data = _check_series(series).set_index("date")["price_npr_per_kg"]
    report: dict[str, dict[str, float | int | None]] = {}
    for horizon in range(1, MAX_FORECAST_HORIZON + 1):
        targets = data.index + pd.Timedelta(days=horizon)
        predictions = pd.Series(data.to_numpy(), index=targets)
        actual = data[data.index >= test_start]
        observed = actual.index.intersection(predictions.index)
        if observed.empty:
            report[str(horizon)] = {
                "observations": 0, "mae_npr_per_kg": None, "rmse_npr_per_kg": None,
            }
        else:
            report[str(horizon)] = {
                "observations": len(observed),
                **_regression_metrics(actual.loc[observed], predictions.loc[observed].to_numpy()),
            }
    return report


def train_price_model(
    series: pd.DataFrame,
    random_state: int = 42,
    n_estimators: int = 300,
) -> PriceTrainingResult:
    """Select a model using validation data and keep the test split untouched."""
    supervised = build_price_features(series)
    if len(supervised) < 45:
        raise ValueError("At least 59 valid observations are required for chronological evaluation")

    x = supervised.loc[:, FEATURE_COLUMNS]
    y = supervised["target_price"]
    train_end = int(len(supervised) * 0.70)
    validation_end = int(len(supervised) * 0.85)
    if train_end < 20 or validation_end <= train_end or validation_end >= len(supervised):
        raise ValueError("Not enough observations for chronological train/validation/test splits")

    candidate = RandomForestRegressor(
        n_estimators=n_estimators,
        random_state=random_state,
        min_samples_leaf=2,
        n_jobs=-1,
    )
    candidate.fit(x.iloc[:train_end], y.iloc[:train_end])
    validation_predictions = candidate.predict(x.iloc[train_end:validation_end])
    validation_metrics = _regression_metrics(
        y.iloc[train_end:validation_end], validation_predictions
    )
    validation_baseline_predictions = x.iloc[train_end:validation_end]["lag_1"].to_numpy()
    validation_baseline_metrics = _regression_metrics(
        y.iloc[train_end:validation_end], validation_baseline_predictions
    )

    # Select using validation MAE only. The test split is reserved for final reporting.
    use_random_forest = (
        validation_metrics["mae_npr_per_kg"]
        < validation_baseline_metrics["mae_npr_per_kg"]
    )
    selected_model_name = (
        "random_forest" if use_random_forest else "previous_observation_baseline"
    )

    test_candidate = RandomForestRegressor(
        n_estimators=n_estimators,
        random_state=random_state,
        min_samples_leaf=2,
        n_jobs=-1,
    )
    test_candidate.fit(x.iloc[:validation_end], y.iloc[:validation_end])
    random_forest_test_predictions = test_candidate.predict(x.iloc[validation_end:])
    baseline_test_predictions = x.iloc[validation_end:]["lag_1"].to_numpy()
    random_forest_test_metrics = _regression_metrics(
        y.iloc[validation_end:], random_forest_test_predictions
    )
    baseline_test_metrics = _regression_metrics(
        y.iloc[validation_end:], baseline_test_predictions
    )

    if use_random_forest:
        selected_test_predictions = random_forest_test_predictions
        serving_model: Any = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=random_state,
            min_samples_leaf=2,
            n_jobs=-1,
        )
        serving_model.fit(x, y)
    else:
        selected_test_predictions = baseline_test_predictions
        serving_model = PreviousObservationBaselineRegressor()

    selected_test_metrics = _regression_metrics(y.iloc[validation_end:], selected_test_predictions)
    selected_validation_metrics = (
        validation_metrics if use_random_forest else validation_baseline_metrics
    )
    metrics = {
        "observations": len(series),
        "supervised_rows": len(supervised),
        "feature_columns": FEATURE_COLUMNS,
        "random_state": random_state,
        "n_estimators": n_estimators,
        "split": {
            "train_rows": int(train_end),
            "validation_rows": int(validation_end - train_end),
            "test_rows": int(len(supervised) - validation_end),
            "method": "chronological 70/15/15",
        },
        "selected_model": selected_model_name,
        "model_selection": "selected by validation MAE; test split reserved for final evaluation",
        "validation": selected_validation_metrics,
        "random_forest_validation": validation_metrics,
        "previous_observation_baseline_validation": validation_baseline_metrics,
        "test": selected_test_metrics,
        "random_forest_test": random_forest_test_metrics,
        "previous_observation_baseline_test": baseline_test_metrics,
        "evaluation_note": (
            "One-step-ahead chronological backtest. Each test prediction uses only "
            "observations available before its target date. It is not a seven-day "
            "out-of-sample backtest."
        ),
        "persistence_calendar_horizon_test": evaluate_persistence_horizons(
            series, pd.Timestamp(supervised.iloc[validation_end]["date"])
        ),
        "forecast_note": (
            "Seven consecutive calendar-day estimates are recursive forecasts. "
            "Historical gaps are preserved; no missing market observations are filled."
        ),
    }
    return PriceTrainingResult(model=serving_model, metrics=metrics)


def forecast_price(
    model: Any,
    series: pd.DataFrame,
    horizon: int = MAX_FORECAST_HORIZON,
) -> list[dict[str, str | float | int]]:
    """Return recursive future daily estimates without inventing historical observations."""
    if not 1 <= horizon <= MAX_FORECAST_HORIZON:
        raise ValueError(f"horizon must be between 1 and {MAX_FORECAST_HORIZON}")
    history = _check_series(series).copy()
    forecasts: list[dict[str, str | float | int]] = []
    for step in range(1, horizon + 1):
        target_date = pd.Timestamp(history.iloc[-1]["date"]) + pd.Timedelta(days=1)
        features = pd.DataFrame(
            [_make_features(history, target_date)], columns=FEATURE_COLUMNS
        )
        prediction = max(0.0, float(model.predict(features)[0]))
        forecasts.append(
            {
                "date": target_date.date().isoformat(),
                "predicted_price_npr_per_kg": prediction,
                "forecast_horizon_days": step,
            }
        )
        history.loc[len(history)] = [target_date, prediction]
    return forecasts


def save_price_training_result(
    result: PriceTrainingResult, output_dir: str | Path, commodity: str
) -> None:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", commodity.lower()).strip("-") or "commodity"
    joblib.dump(result.model, destination / f"{slug}.joblib")
    with (destination / f"{slug}_metrics.json").open("w", encoding="utf-8") as file:
        json.dump(
            {"commodity": commodity, **result.metrics},
            file,
            indent=2,
            ensure_ascii=False,
        )
