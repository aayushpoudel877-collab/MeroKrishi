"""Crop model artifact integrity and availability tests."""

import hashlib
import json
from pathlib import Path

import joblib
import pytest
from fastapi import HTTPException

from app.ml.crop_model import train_crop_model
from app.ml.crop_service import _load_bundle_cached, get_crop_model
from app.ml.datasets import load_crop_dataset

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture()
def crop_artifact(tmp_path: Path) -> tuple[Path, Path]:
    dataset = load_crop_dataset(ROOT / "data/raw/crop_recommendation.csv")
    trained = train_crop_model(dataset, n_estimators=10, cv_folds=3)
    artifact = tmp_path / "crop_recommendation.joblib"
    manifest_path = tmp_path / "crop_model_manifest.json"
    joblib.dump(trained.model, artifact)
    artifact_hash = hashlib.sha256(artifact.read_bytes()).hexdigest()
    dataset_ranges = {
        feature: [float(dataset[feature].min()), float(dataset[feature].max())]
        for feature in ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
    }
    manifest = {
        "model_type": "crop",
        "version": f"crop-rf-{artifact_hash[:12]}",
        "dataset_sha256": "b" * 64,
        "artifact_sha256": artifact_hash,
        "feature_order": ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"],
        "feature_ranges": dataset_ranges,
        "metrics": trained.metrics,
    }
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return artifact, manifest_path


def test_crop_model_loader_verifies_manifest_and_artifact(crop_artifact) -> None:
    artifact, manifest = crop_artifact
    _load_bundle_cached.cache_clear()

    bundle = _load_bundle_cached(str(artifact), str(manifest))

    assert bundle.version == f"crop-rf-{hashlib.sha256(artifact.read_bytes()).hexdigest()[:12]}"
    assert bundle.dataset_sha256 == "b" * 64
    assert bundle.model.n_features_in_ == 7


def test_crop_model_loader_rejects_tampered_artifact(crop_artifact) -> None:
    artifact, manifest = crop_artifact
    artifact.write_bytes(artifact.read_bytes() + b"tampered")
    _load_bundle_cached.cache_clear()

    with pytest.raises(RuntimeError, match="checksum"):
        _load_bundle_cached(str(artifact), str(manifest))


def test_crop_model_loader_rejects_wrong_feature_order(crop_artifact) -> None:
    artifact, manifest_path = crop_artifact
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["feature_order"] = ["P", "N", "K", "temperature", "humidity", "ph", "rainfall"]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    _load_bundle_cached.cache_clear()

    with pytest.raises(RuntimeError, match="feature order"):
        _load_bundle_cached(str(artifact), str(manifest_path))



def test_crop_model_loader_rejects_missing_training_domain(crop_artifact) -> None:
    artifact, manifest_path = crop_artifact
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.pop("feature_ranges")
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    _load_bundle_cached.cache_clear()

    with pytest.raises(RuntimeError, match="feature ranges"):
        _load_bundle_cached(str(artifact), str(manifest_path))


def test_crop_model_dependency_returns_service_unavailable_without_artifact(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("MEROKRISHI_CROP_MODEL_PATH", str(tmp_path / "missing.joblib"))
    monkeypatch.setenv(
        "MEROKRISHI_CROP_MODEL_MANIFEST",
        str(tmp_path / "missing-manifest.json"),
    )
    _load_bundle_cached.cache_clear()

    with pytest.raises(HTTPException) as error:
        get_crop_model()

    assert error.value.status_code == 503
