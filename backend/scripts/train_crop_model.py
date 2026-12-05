"""Train the crop recommender and write a checksummed model manifest."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from app.ml.crop_model import save_training_result, train_crop_model
from app.ml.datasets import load_crop_dataset

ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = ROOT / "data/raw/crop_recommendation.csv"
DEFAULT_ARTIFACT_DIR = ROOT / "backend/artifacts"


def sha256_file(path: Path) -> str:
    """Return a streaming SHA-256 digest for reproducibility metadata."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    dataset = load_crop_dataset(DATASET_PATH)
    dataset_hash = sha256_file(DATASET_PATH)
    result = train_crop_model(dataset)
    output_dir = Path(os.getenv("MEROKRISHI_CROP_ARTIFACT_DIR", str(DEFAULT_ARTIFACT_DIR)))
    save_training_result(result, output_dir)

    artifact_path = output_dir / "crop_recommendation.joblib"
    artifact_hash = sha256_file(artifact_path)
    manifest = {
        "model_type": "crop",
        "version": f"crop-rf-{artifact_hash[:12]}",
        "dataset_sha256": dataset_hash,
        "artifact_sha256": artifact_hash,
        "feature_order": ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"],
        "feature_ranges": {
            feature: [float(dataset[feature].min()), float(dataset[feature].max())]
            for feature in ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
        },
        "metrics": result.metrics,
    }
    manifest_path = output_dir / "crop_model_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(f"Crop model artifact: {artifact_path}")
    print(f"Crop model manifest: {manifest_path}")
    print(f"Model version: {manifest['version']}")
    print(f"Dataset SHA-256: {dataset_hash}")


if __name__ == "__main__":
    main()
