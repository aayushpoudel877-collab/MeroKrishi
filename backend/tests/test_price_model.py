from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

from app.ml.datasets import load_price_dataset, prepare_price_series
from app.ml.price_model import (
    FEATURE_COLUMNS,
    PreviousObservationBaselineRegressor,
    build_price_features,
    evaluate_persistence_horizons,
    forecast_price,
    save_price_training_result,
    train_price_model,
)

ROOT = Path(__file__).resolve().parents[2]


def _sample_series(rows: int = 140) -> pd.DataFrame:
    dates = pd.date_range("2022-01-01", periods=rows, freq="D")
    values = 40 + np.arange(rows) * 0.08 + np.sin(np.arange(rows) / 5) * 3
    return pd.DataFrame({"date": dates, "price_npr_per_kg": values})


def test_feature_builder_uses_prior_observations_only() -> None:
    series = _sample_series(40)
    features = build_price_features(series)

    assert list(features.loc[:, FEATURE_COLUMNS].columns) == FEATURE_COLUMNS
    assert features.iloc[0]["lag_1"] == pytest.approx(series.iloc[13]["price_npr_per_kg"])
    assert features.iloc[0]["target_price"] == pytest.approx(series.iloc[14]["price_npr_per_kg"])
    assert features.iloc[0]["rolling_mean_3"] == pytest.approx(
        series.iloc[11:14]["price_npr_per_kg"].mean()
    )


def test_price_model_trains_and_forecasts_seven_future_days() -> None:
    series = _sample_series()
    result = train_price_model(series, n_estimators=20)
    forecast = forecast_price(result.model, series, horizon=7)

    assert len(forecast) == 7
    assert forecast[0]["date"] == (series.iloc[-1]["date"] + pd.Timedelta(days=1)).date().isoformat()
    assert forecast[-1]["forecast_horizon_days"] == 7
    assert all(item["predicted_price_npr_per_kg"] >= 0 for item in forecast)
    assert result.metrics["test"]["mae_npr_per_kg"] >= 0
    assert result.metrics["previous_observation_baseline_test"]["mae_npr_per_kg"] >= 0
    assert result.metrics["split"]["method"] == "chronological 70/15/15"
    assert result.metrics["selected_model"] in {
        "random_forest",
        "previous_observation_baseline",
    }
    expected_test_mae = result.metrics[
        "random_forest_test"
        if result.metrics["selected_model"] == "random_forest"
        else "previous_observation_baseline_test"
    ]["mae_npr_per_kg"]
    assert result.metrics["test"]["mae_npr_per_kg"] == pytest.approx(expected_test_mae)



def test_previous_observation_baseline_repeats_latest_observation() -> None:
    model = PreviousObservationBaselineRegressor()
    features = pd.DataFrame({"lag_1": [12.5, 18.0, 21.25]})

    predictions = model.predict(features)

    assert predictions.tolist() == [12.5, 18.0, 21.25]


def test_forecast_rejects_horizon_over_seven_days() -> None:
    series = _sample_series()
    result = train_price_model(series, n_estimators=10)

    with pytest.raises(ValueError, match="horizon"):
        forecast_price(result.model, series, horizon=8)



def test_selected_price_model_artifact_can_be_saved_and_reloaded(tmp_path: Path) -> None:
    series = _sample_series()
    result = train_price_model(series, n_estimators=10)

    save_price_training_result(result, tmp_path, "Test Commodity")
    loaded_model = joblib.load(tmp_path / "test-commodity.joblib")
    forecast = forecast_price(loaded_model, series, horizon=7)

    assert len(forecast) == 7
    assert (tmp_path / "test-commodity_metrics.json").is_file()


def test_model_runs_on_committed_kalimati_commodity() -> None:
    prices = load_price_dataset(ROOT / "data/raw/kalimati_prices_selected_2013_2021.csv")
    commodity = min(prices["commodity"].unique())
    series = prepare_price_series(prices, commodity)
    result = train_price_model(series, n_estimators=20)

    assert result.metrics["observations"] > 1000
    assert result.metrics["test"]["rmse_npr_per_kg"] >= 0


def test_persistence_backtest_preserves_calendar_gaps_and_test_boundary() -> None:
    dates = pd.date_range("2020-01-01", periods=40).delete(37)
    values = (dates - dates[0]).days.astype(float)
    series = pd.DataFrame({"date": dates, "price_npr_per_kg": values})

    report = evaluate_persistence_horizons(series, pd.Timestamp("2020-02-05"))

    assert report["1"]["observations"] == 3
    assert report["7"]["observations"] == 4
    assert report["7"]["mae_npr_per_kg"] == pytest.approx(7)
    assert report["7"]["rmse_npr_per_kg"] == pytest.approx(7)
