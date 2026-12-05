"""Authenticated farmer recommendation-history endpoints."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser
from app.db.models import CropRecommendation, ModelVersion
from app.db.session import get_db
from app.schemas.crop import CropRecommendationItem

router = APIRouter(prefix="/history", tags=["farmer history"])
DatabaseSession = Annotated[Session, Depends(get_db)]


class RecommendationInput(BaseModel):
    """Original soil and weather values saved with a recommendation."""

    nitrogen: float
    phosphorus: float
    potassium: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float


class RecommendationHistoryItem(BaseModel):
    """A farmer-owned recommendation with model provenance."""

    id: int
    input: RecommendationInput
    recommendations: list[CropRecommendationItem]
    model_version: str | None
    dataset_sha256: str | None
    created_at: datetime


class RecommendationHistoryPage(BaseModel):
    """Offset-paginated history response."""

    items: list[RecommendationHistoryItem]
    total: int
    limit: int
    offset: int


@router.get("/recommendations", response_model=RecommendationHistoryPage)
def list_recommendation_history(
    user: CurrentUser,
    db: DatabaseSession,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> RecommendationHistoryPage:
    """Return only the authenticated farmer's recommendations, newest first."""
    ownership_filter = CropRecommendation.user_id == user.id
    total = db.scalar(
        select(func.count(CropRecommendation.id)).where(ownership_filter)
    ) or 0
    rows = db.execute(
        select(CropRecommendation, ModelVersion)
        .outerjoin(
            ModelVersion,
            CropRecommendation.model_version_id == ModelVersion.id,
        )
        .where(ownership_filter)
        .order_by(CropRecommendation.created_at.desc(), CropRecommendation.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()

    items = [
        RecommendationHistoryItem(
            id=record.id,
            input=RecommendationInput(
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
                for item in record.recommendations
            ],
            model_version=version.version if version else None,
            dataset_sha256=version.dataset_hash if version else None,
            created_at=record.created_at,
        )
        for record, version in rows
    ]
    return RecommendationHistoryPage(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
    )
