"""Crop recommendation endpoint backed by the trained Random Forest model."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser
from app.db.models import CropRecommendation, ModelVersion
from app.db.session import get_db
from app.ml.crop_model import FEATURES, rank_crops
from app.ml.crop_service import CropModelBundle, get_crop_model
from app.schemas.crop import (
    CropPredictionInput,
    CropRecommendationItem,
    CropRecommendationRequest,
    CropRecommendationResponse,
)

router = APIRouter(prefix="/crop", tags=["crop recommendations"])
DatabaseSession = Annotated[Session, Depends(get_db)]
CropModel = Annotated[CropModelBundle, Depends(get_crop_model)]


def _get_or_create_model_version(db: Session, bundle: CropModelBundle) -> ModelVersion:
    """Register the exact artifact used by inference and keep one active crop version."""
    version = db.scalar(
        select(ModelVersion).where(
            ModelVersion.model_type == "crop",
            ModelVersion.version == bundle.version,
        )
    )
    if version is None:
        active_versions = db.scalars(
            select(ModelVersion).where(
                ModelVersion.model_type == "crop",
                ModelVersion.status == "active",
            )
        ).all()
        for active_version in active_versions:
            active_version.status = "retired"
        try:
            with db.begin_nested():
                version = ModelVersion(
                    model_type="crop",
                    version=bundle.version,
                    artifact_path=bundle.artifact_path,
                    dataset_hash=bundle.dataset_sha256,
                    metrics=bundle.metrics,
                    status="active",
                )
                db.add(version)
                db.flush()
        except IntegrityError:
            # Another request may have registered this same version concurrently.
            version = db.scalar(
                select(ModelVersion).where(
                    ModelVersion.model_type == "crop",
                    ModelVersion.version == bundle.version,
                )
            )
            if version is None:
                raise
    elif version.dataset_hash != bundle.dataset_sha256:
        raise RuntimeError("Registered crop model version has a different dataset hash")
    elif version.status != "active":
        active_versions = db.scalars(
            select(ModelVersion).where(
                ModelVersion.model_type == "crop",
                ModelVersion.status == "active",
            )
        ).all()
        for active_version in active_versions:
            active_version.status = "retired"
        version.status = "active"
    return version


@router.post(
    "/recommendations",
    response_model=CropRecommendationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_crop_recommendation(
    payload: CropRecommendationRequest,
    user: CurrentUser,
    db: DatabaseSession,
    bundle: CropModel,
) -> CropRecommendationResponse:
    """Generate, rank and persist up to three crop suggestions for a farmer."""
    feature_values = {
        "N": payload.nitrogen,
        "P": payload.phosphorus,
        "K": payload.potassium,
        "temperature": payload.temperature,
        "humidity": payload.humidity,
        "ph": payload.ph,
        "rainfall": payload.rainfall,
    }
    model_input = {feature: feature_values[feature] for feature in FEATURES}
    input_names = {
        "N": "nitrogen",
        "P": "phosphorus",
        "K": "potassium",
        "temperature": "temperature",
        "humidity": "humidity",
        "ph": "ph",
        "rainfall": "rainfall",
    }
    for feature, value in model_input.items():
        lower, upper = bundle.feature_ranges[feature]
        if not lower <= value <= upper:
            input_name = input_names[feature]
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=(
                    f"{input_name} is outside the model training-data range "
                    f"({lower:g} to {upper:g}). Use measurements within the "
                    "documented training domain."
                ),
            )
    ranked = rank_crops(bundle.model, model_input, top_n=3)
    model_version = _get_or_create_model_version(db, bundle)

    record = CropRecommendation(
        user_id=user.id,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        temperature=payload.temperature,
        humidity=payload.humidity,
        ph=payload.ph,
        rainfall=payload.rainfall,
        recommendations=ranked,
        model_version_id=model_version.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return CropRecommendationResponse(
        id=record.id,
        input=CropPredictionInput(
            nitrogen=record.nitrogen,
            phosphorus=record.phosphorus,
            potassium=record.potassium,
            temperature=record.temperature,
            humidity=record.humidity,
            ph=record.ph,
            rainfall=record.rainfall,
        ),
        recommendations=[
            CropRecommendationItem(crop=item["crop"], model_score=item["score"])
            for item in ranked
        ],
        model_version=bundle.version,
        dataset_sha256=bundle.dataset_sha256,
        created_at=record.created_at,
    )
