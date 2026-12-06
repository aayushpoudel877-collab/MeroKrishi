"""Initial relational schema for MeroKrishi application data."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    """Farmer or administrator account."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('farmer', 'admin')", name="ck_users_role"),
        UniqueConstraint("email", name="uq_users_email"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, server_default="farmer")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class ModelVersion(Base):
    """Record describing a trained or deployed model artifact."""

    __tablename__ = "model_versions"
    __table_args__ = (
        UniqueConstraint("model_type", "version", name="uq_model_versions_type_version"),
        CheckConstraint("model_type IN ('crop', 'price')", name="ck_model_versions_type"),
        CheckConstraint(
            "status IN ('candidate', 'active', 'retired', 'rejected')",
            name="ck_model_versions_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(80), nullable=False)
    artifact_path: Mapped[str] = mapped_column(String(500), nullable=False)
    dataset_hash: Mapped[str | None] = mapped_column(String(64))
    metrics: Mapped[dict | None] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="candidate")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class CropRecommendation(Base):
    """Input values and ranked crop results returned for a farmer."""

    __tablename__ = "crop_recommendations"
    __table_args__ = (Index("ix_crop_recommendations_user_created", "user_id", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    nitrogen: Mapped[float] = mapped_column(nullable=False)
    phosphorus: Mapped[float] = mapped_column(nullable=False)
    potassium: Mapped[float] = mapped_column(nullable=False)
    temperature: Mapped[float] = mapped_column(nullable=False)
    humidity: Mapped[float] = mapped_column(nullable=False)
    ph: Mapped[float] = mapped_column(nullable=False)
    rainfall: Mapped[float] = mapped_column(nullable=False)
    recommendations: Mapped[list] = mapped_column(JSON, nullable=False)
    model_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("model_versions.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class PriceRecord(Base):
    """Normalized historical wholesale price observation with provenance."""

    __tablename__ = "price_records"
    __table_args__ = (
        UniqueConstraint(
            "commodity", "grade", "market", "observed_on", name="uq_price_records_observation"
        ),
        Index("ix_price_records_commodity_date", "commodity", "observed_on"),
        CheckConstraint("minimum_price >= 0", name="ck_price_records_minimum_nonnegative"),
        CheckConstraint("maximum_price >= minimum_price", name="ck_price_records_range"),
        CheckConstraint("average_price >= 0", name="ck_price_records_average_nonnegative"),
        CheckConstraint(
            "average_price BETWEEN minimum_price AND maximum_price",
            name="ck_price_records_average_within_range",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    commodity: Mapped[str] = mapped_column(String(120), nullable=False)
    grade: Mapped[str] = mapped_column(String(80), nullable=False, server_default="")
    market: Mapped[str] = mapped_column(String(120), nullable=False, server_default="Kalimati")
    observed_on: Mapped[date] = mapped_column(Date, nullable=False)
    unit: Mapped[str] = mapped_column(String(30), nullable=False, server_default="NPR/kg")
    minimum_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    maximum_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    average_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    source_name: Mapped[str] = mapped_column(String(160), nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text)
    source_record_id: Mapped[str | None] = mapped_column(String(255))
    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class ForecastRun(Base):
    """One execution of a price model for a commodity and market."""

    __tablename__ = "forecast_runs"
    __table_args__ = (
        CheckConstraint("horizon_days BETWEEN 1 AND 7", name="ck_forecast_runs_horizon"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    commodity: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    market: Mapped[str] = mapped_column(String(120), nullable=False, server_default="Kalimati")
    model_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("model_versions.id", ondelete="SET NULL")
    )
    data_through_date: Mapped[date | None] = mapped_column(Date)
    horizon_days: Mapped[int] = mapped_column(Integer, nullable=False, server_default="7")
    forecast_generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class ForecastPoint(Base):
    """A single dated price estimate belonging to a forecast run."""

    __tablename__ = "forecast_points"
    __table_args__ = (
        UniqueConstraint("forecast_run_id", "forecast_date", name="uq_forecast_points_date"),
        CheckConstraint("predicted_price >= 0", name="ck_forecast_points_nonnegative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    forecast_run_id: Mapped[int] = mapped_column(
        ForeignKey("forecast_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    forecast_date: Mapped[date] = mapped_column(Date, nullable=False)
    predicted_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    lower_bound: Mapped[Decimal | None] = mapped_column(Numeric(12, 4))
    upper_bound: Mapped[Decimal | None] = mapped_column(Numeric(12, 4))


class AuditLog(Base):
    """Administrative activity record; never store credentials or tokens here."""

    __tablename__ = "audit_logs"
    __table_args__ = (Index("ix_audit_logs_created_at", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(120))
    details: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class RevokedAccessToken(Base):
    """A token fingerprint retained until the signed token expires."""

    __tablename__ = "revoked_access_tokens"

    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
