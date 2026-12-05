"""Crop recommendation endpoint backed by the trained Random Forest model."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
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
    # Keep the model input order explicit and identical to the training contract.
    model_input = {feature: feature_values[feature] for feature in FEATURES}
    ranked = rank_crops(bundle.model, model_input, top_n=3)

    model_version = db.scalar(
        select(ModelVersion).where(
            ModelVersion.model_type == "crop",
            ModelVersion.version == bundle.version,
        )
    )
    if model_version is None:
        model_version = ModelVersion(
            model_type="crop",
            version=bundle.version,
            artifact_path="configured crop model artifact",
            dataset_hash=bundle.dataset_sha256,
            metrics=bundle.metrics,
            status="active",
        )
        db.add(model_version)
        db.flush()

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
