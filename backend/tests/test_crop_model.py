from app.ml.crop_model import rank_crops, train_crop_model
from app.ml.datasets import load_crop_dataset

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_crop_model_trains_and_returns_top_three() -> None:
    data = load_crop_dataset(ROOT / "data/raw/crop_recommendation.csv")
    result = train_crop_model(data, n_estimators=10, cv_folds=3)

    assert result.metrics["random_forest"]["accuracy"] >= 0
    assert result.metrics["decision_tree_baseline"]["f1_macro"] >= 0
    assert len(result.metrics["random_forest"]["class_order"]) == 22

    recommendations = rank_crops(
        result.model,
        {
            "N": 90,
            "P": 42,
            "K": 43,
            "temperature": 20.88,
            "humidity": 82.0,
            "ph": 6.5,
            "rainfall": 202.9,
        },
    )

    assert len(recommendations) == 3
    assert all(0 <= item["score"] <= 1 for item in recommendations)
    assert recommendations[0]["score"] >= recommendations[1]["score"]
    assert recommendations[1]["score"] >= recommendations[2]["score"]
