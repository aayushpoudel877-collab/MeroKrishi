from pathlib import Path

from app.ml.crop_model import save_training_result, train_crop_model
from app.ml.datasets import load_crop_dataset

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    dataset = load_crop_dataset(ROOT / "data/raw/crop_recommendation.csv")
    result = train_crop_model(dataset)
    save_training_result(result, ROOT / "backend/artifacts")
    print("Training completed. Metrics saved to backend/artifacts/crop_metrics.json")


if __name__ == "__main__":
    main()
