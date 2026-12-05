"""Load and verify the configured crop recommendation artifact."""

from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
from fastapi import HTTPException, status

from app.ml.crop_model import FEATURES

_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_ARTIFACT = _REPOSITORY_ROOT / "backend" / "artifacts" / "crop_recommendation.joblib"


@dataclass(frozen=True)
class CropModelBundle:
    """Trusted in-process model and its reproducibility metadata."""

    model: Any
    version: str
    dataset_sha256: str
    metrics: dict[str, Any]
    artifact_path: str
    feature_ranges: dict[str, tuple[float, float]]


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@lru_cache(maxsize=4)
def _load_bundle_cached(artifact_path: str, manifest_path: str) -> CropModelBundle:
    artifact = Path(artifact_path)
    manifest_file = Path(manifest_path)
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        expected_artifact_hash = manifest["artifact_sha256"]
        dataset_hash = manifest["dataset_sha256"]
        version = manifest["version"]
        metrics = manifest["metrics"]
        feature_order = manifest["feature_order"]
        raw_feature_ranges = manifest.get("feature_ranges")
        if manifest.get("model_type") != "crop":
            raise ValueError("Artifact manifest is not for a crop model")
        if feature_order != FEATURES:
            raise ValueError("Crop model feature order does not match the API contract")
        if not isinstance(version, str) or not version.startswith("crop-rf-"):
            raise ValueError("Crop model version is invalid")
        if not isinstance(dataset_hash, str) or len(dataset_hash) != 64:
            raise ValueError("Crop model dataset hash is invalid")
        if not isinstance(expected_artifact_hash, str) or len(expected_artifact_hash) != 64:
            raise ValueError("Crop model artifact checksum is invalid")
        if version != f"crop-rf-{expected_artifact_hash[:12]}":
            raise ValueError("Crop model version does not match its artifact checksum")
        if _sha256_file(artifact) != expected_artifact_hash:
            raise ValueError("Crop model artifact checksum does not match its manifest")
        model = joblib.load(artifact)
        if not hasattr(model, "predict_proba") or not hasattr(model, "classes_"):
            raise ValueError("Crop model does not support probability ranking")
        if getattr(model, "n_features_in_", None) != len(FEATURES):
            raise ValueError("Crop model has an unexpected feature count")
        model_feature_names = getattr(model, "feature_names_in_", None)
        if model_feature_names is not None and list(model_feature_names) != FEATURES:
            raise ValueError("Crop model was trained with a different feature order")
        if len(model.classes_) < 2:
            raise ValueError("Crop model must contain at least two crop classes")
        if not isinstance(raw_feature_ranges, dict) or set(raw_feature_ranges) != set(FEATURES):
            raise ValueError("Crop model feature ranges do not match the API contract")
        feature_ranges: dict[str, tuple[float, float]] = {}
        for feature in FEATURES:
            bounds = raw_feature_ranges[feature]
            if (
                not isinstance(bounds, list)
                or len(bounds) != 2
                or not all(
                    isinstance(value, (int, float)) and not isinstance(value, bool)
                    for value in bounds
                )
            ):
                raise ValueError(f"Crop model feature range is invalid for {feature}")
            lower, upper = float(bounds[0]), float(bounds[1])
            if not math.isfinite(lower) or not math.isfinite(upper) or lower > upper:
                raise ValueError(f"Crop model feature range is invalid for {feature}")
            feature_ranges[feature] = (lower, upper)
        if not isinstance(metrics, dict):
            raise TypeError("Crop model metrics are missing or have an invalid type")
    except Exception as exc:
        raise RuntimeError(f"Crop model artifact is missing or invalid: {exc}") from exc
    return CropModelBundle(
        model=model,
        version=version,
        dataset_sha256=dataset_hash,
        metrics=metrics,
        artifact_path=str(artifact),
        feature_ranges=feature_ranges,
    )


def get_crop_model() -> CropModelBundle:
    """FastAPI dependency that returns the verified configured crop model."""
    artifact = Path(os.getenv("MEROKRISHI_CROP_MODEL_PATH", str(_DEFAULT_ARTIFACT))).resolve()
    manifest = Path(
        os.getenv("MEROKRISHI_CROP_MODEL_MANIFEST", str(artifact.with_name("crop_model_manifest.json")))
    ).resolve()
    try:
        return _load_bundle_cached(str(artifact), str(manifest))
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Crop recommendation model is unavailable. Train and configure a verified model artifact.",
        ) from exc
