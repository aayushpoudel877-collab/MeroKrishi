"""Train one seven-day price model for each supported Kalimati commodity."""

from pathlib import Path

from app.ml.datasets import load_price_dataset, prepare_price_series
from app.ml.price_model import save_price_training_result, train_price_model

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    prices = load_price_dataset(ROOT / "data/raw/kalimati_prices_selected_2013_2021.csv")
    output_dir = ROOT / "backend/artifacts/price_forecasts"
    for commodity in sorted(prices["commodity"].unique()):
        series = prepare_price_series(prices, commodity)
        result = train_price_model(series)
        save_price_training_result(result, output_dir, commodity)
        test = result.metrics["test"]
        baseline = result.metrics["previous_observation_baseline_test"]
        random_forest = result.metrics["random_forest_test"]
        print(
            f"{commodity}: selected={result.metrics['selected_model']}; "
            f"selected test MAE={test['mae_npr_per_kg']:.3f} NPR/kg; "
            f"Random Forest test MAE={random_forest['mae_npr_per_kg']:.3f} NPR/kg; "
            f"previous-observation test MAE={baseline['mae_npr_per_kg']:.3f} NPR/kg"
        )
    print(f"Training metrics and models saved to {output_dir}")


if __name__ == "__main__":
    main()
