"""Validated request and response schemas for crop recommendations."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CropRecommendationRequest(BaseModel):
    """Soil and weather inputs using the units expected by the training dataset."""

    model_config = ConfigDict(extra="forbid")

    nitrogen: float = Field(ge=0, le=500, allow_inf_nan=False, description="Soil nitrogen value in the dataset's N unit")
    phosphorus: float = Field(ge=0, le=500, allow_inf_nan=False, description="Soil phosphorus value in the dataset's P unit")
    potassium: float = Field(ge=0, le=500, allow_inf_nan=False, description="Soil potassium value in the dataset's K unit")
    temperature: float = Field(ge=-50, le=70, allow_inf_nan=False, description="Temperature in degrees Celsius")
    humidity: float = Field(ge=0, le=100, allow_inf_nan=False, description="Relative humidity percentage")
    ph: float = Field(ge=0, le=14, allow_inf_nan=False, description="Soil pH")
    rainfall: float = Field(ge=0, le=10000, allow_inf_nan=False, description="Rainfall in millimetres")


class CropPredictionInput(BaseModel):
    """Normalized input values returned alongside the recommendation."""

    nitrogen: float
    phosphorus: float
    potassium: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float


class CropRecommendationItem(BaseModel):
    """One ranked crop and its uncalibrated Random Forest score."""

    crop: str
    model_score: float = Field(ge=0, le=1)


class CropRecommendationResponse(BaseModel):
    """Persisted crop recommendation and reproducibility metadata."""

    id: int
    input: CropPredictionInput
    recommendations: list[CropRecommendationItem] = Field(min_length=1, max_length=3)
    model_version: str
    dataset_sha256: str = Field(min_length=64, max_length=64)
    created_at: datetime
