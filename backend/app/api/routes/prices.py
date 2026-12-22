"""Public Kalimati vegetable price history and guarded forecast endpoints."""

import re
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from hashlib import sha256
from typing import Annotated

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import ForecastPoint, ForecastRun, ModelVersion, PriceRecord
from app.db.session import get_db
from app.ml.daily_ml import PREDICTIONS
from app.ml.price_model import (
    MIN_HISTORY,
    PreviousObservationBaselineRegressor,
    forecast_price,
)
from app.schemas.prices import (
    ForecastPointResponse,
    PriceForecastResponse,
    PriceHistoryResponse,
    PriceObservation,
    VegetableListResponse,
    VegetableOption,
)
from app.services.market_calendar import NEPAL_TIME, market_today

router = APIRouter(prefix="/prices", tags=["vegetable prices"])
DatabaseSession = Annotated[Session, Depends(get_db)]
MAX_STALE_DAYS = 30


@router.get("/vegetables", response_model=VegetableListResponse)
def list_vegetables(
    db: DatabaseSession,
    market: Annotated[str, Query(min_length=1, max_length=120)] = "Kalimati",
) -> VegetableListResponse:
    """List commodity/grade combinations actually present in the database."""
    rows = db.execute(
        select(
            PriceRecord.commodity,
            PriceRecord.grade,
            PriceRecord.market,
            PriceRecord.unit,
            func.min(PriceRecord.observed_on).label("first_observed_on"),
            func.max(PriceRecord.observed_on).label("last_observed_on"),
            func.count(PriceRecord.id).label("observation_count"),
        )
        .where(PriceRecord.market == market)
        .group_by(
            PriceRecord.commodity,
            PriceRecord.grade,
            PriceRecord.market,
            PriceRecord.unit,
        )
        .order_by(PriceRecord.commodity, PriceRecord.grade)
    ).all()
    return VegetableListResponse(
        items=[
            VegetableOption(
                commodity=row.commodity,
                grade=row.grade,
                market=row.market,
                unit=row.unit,
                first_observed_on=row.first_observed_on,
                last_observed_on=row.last_observed_on,
                observation_count=row.observation_count,
            )
            for row in rows
        ],
        total=len(rows),
    )


@router.get("/history", response_model=PriceHistoryResponse)
@router.get("/{commodity}/history", response_model=PriceHistoryResponse)
def get_price_history(
    commodity: str,
    db: DatabaseSession,
    grade: Annotated[str, Query(max_length=80)] = "",
    market: Annotated[str, Query(min_length=1, max_length=120)] = "Kalimati",
    start_date: date | None = None,
    end_date: date | None = None,
    limit: Annotated[int, Query(ge=1, le=365)] = 90,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PriceHistoryResponse:
    """Return observed prices only; never interpolate or fabricate missing dates."""
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=422, detail="start_date must not be after end_date")
    filters = [
        PriceRecord.commodity == commodity,
        PriceRecord.grade == grade,
        PriceRecord.market == market,
    ]
    if start_date:
        filters.append(PriceRecord.observed_on >= start_date)
    if end_date:
        filters.append(PriceRecord.observed_on <= end_date)

    total = db.scalar(select(func.count(PriceRecord.id)).where(*filters)) or 0
    records = db.scalars(
        select(PriceRecord)
        .where(*filters)
        .order_by(PriceRecord.observed_on.desc(), PriceRecord.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    latest = db.scalar(
        select(func.max(PriceRecord.observed_on)).where(
            PriceRecord.commodity == commodity,
            PriceRecord.grade == grade,
            PriceRecord.market == market,
        )
    )
    if latest is None:
        raise HTTPException(
            status_code=404,
            detail="No price observations found for this commodity and grade",
        )

    return PriceHistoryResponse(
        commodity=commodity,
        grade=grade,
        market=market,
        unit="NPR/kg",
        items=[
            PriceObservation(
                observed_on=item.observed_on,
                commodity=item.commodity,
                grade=item.grade,
                market=item.market,
                unit=item.unit,
                minimum_price=item.minimum_price,
                maximum_price=item.maximum_price,
                average_price=item.average_price,
                source_name=item.source_name,
            )
            for item in records
        ],
        total=total,
        limit=limit,
        offset=offset,
        data_through_date=latest,
    )


@router.get("/forecast", response_model=PriceForecastResponse)
@router.get("/{commodity}/forecast", response_model=PriceForecastResponse)
def forecast_vegetable_price(
    commodity: str,
    db: DatabaseSession,
    grade: Annotated[str, Query(max_length=80)] = "",
    market: Annotated[str, Query(min_length=1, max_length=120)] = "Kalimati",
    horizon: Annotated[int, Query(ge=1, le=7)] = 7,
    historical: bool = False,
) -> PriceForecastResponse:
    """Generate a baseline forecast, with explicit opt-in for stale data."""
    records = db.scalars(
        select(PriceRecord)
        .where(
            PriceRecord.commodity == commodity,
            PriceRecord.grade == grade,
            PriceRecord.market == market,
        )
        .order_by(PriceRecord.observed_on)
    ).all()
    if len(records) < MIN_HISTORY:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"At least {MIN_HISTORY} valid observations are required for forecasting",
        )
    data_through = records[-1].observed_on
    today = market_today()
    source_is_stale = data_through < today - timedelta(days=MAX_STALE_DAYS)
    data_is_current = data_through + timedelta(days=1) >= today
    if source_is_stale and not historical:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Latest observation is {data_through.isoformat()}. "
                "Forecasting is disabled because this dataset is more than "
                f"{MAX_STALE_DAYS} days old. Import a recent, verified market dataset first."
            ),
        )

    if not data_is_current and not historical:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Latest observation is {data_through.isoformat()}. "
                "The forecast would start in the past. Use historical mode to view it."
            ),
        )

    series = pd.DataFrame(
        [
            {"date": item.observed_on, "price_npr_per_kg": float(item.average_price)}
            for item in records
        ]
    )
    try:
        predictions = forecast_price(
            PreviousObservationBaselineRegressor(),
            series,
            horizon=horizon,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    digest_input = "\n".join(
        "|".join(
            (
                item.commodity,
                item.grade,
                item.market,
                item.observed_on.isoformat(),
                item.unit,
                str(item.minimum_price),
                str(item.maximum_price),
                str(item.average_price),
                item.source_name,
                item.source_url or "",
            )
        )
        for item in records
    )
    dataset_hash = sha256(digest_input.encode("utf-8")).hexdigest()
    slug = re.sub(r"[^a-z0-9]+", "-", commodity.lower()).strip("-")[:36] or "commodity"
    model_version_name = f"price-baseline-{slug}-{dataset_hash[:20]}"
    model_version = db.scalar(
        select(ModelVersion).where(
            ModelVersion.model_type == "price",
            ModelVersion.version == model_version_name,
        )
    )
    if model_version is None:
        model_version = ModelVersion(
            model_type="price",
            version=model_version_name,
            artifact_path="builtin:previous-observation-baseline",
            dataset_hash=dataset_hash,
            metrics={
                "selected_model": "previous_observation_baseline",
                "grade": grade,
                "selection_reason": "Current validated serving baseline; not a fitted ML model.",
                "forecast_method": "recursive persistence baseline",
            },
            status="active",
        )
        try:
            with db.begin_nested():
                db.add(model_version)
                db.flush()
        except IntegrityError:
            model_version = db.scalar(
                select(ModelVersion).where(
                    ModelVersion.model_type == "price",
                    ModelVersion.version == model_version_name,
                )
            )
            if model_version is None:
                raise

    # Older releases stored the complete input hash but omitted grade from metadata.
    # The full hash includes grade on every observation, so an exact match identifies it.
    if model_version.dataset_hash == dataset_hash and "grade" not in (model_version.metrics or {}):
        model_version.metrics = {**(model_version.metrics or {}), "grade": grade}

    run = ForecastRun(
        commodity=commodity,
        market=market,
        model_version_id=model_version.id,
        data_through_date=data_through,
        horizon_days=horizon,
    )
    db.add(run)
    db.flush()
    points = [
        ForecastPoint(
            forecast_run_id=run.id,
            forecast_date=date.fromisoformat(item["date"]),
            predicted_price=Decimal(str(item["predicted_price_npr_per_kg"])).quantize(
                Decimal("0.0001")
            ),
        )
        for item in predictions
    ]
    db.add_all(points)
    db.commit()
    db.refresh(run)

    return PriceForecastResponse(
        commodity=commodity,
        grade=grade,
        market=market,
        unit="NPR/kg",
        model_version=model_version_name,
        model_type="previous_observation_baseline",
        dataset_sha256=dataset_hash,
        source_names=sorted({item.source_name for item in records}),
        forecast_as_of=data_through,
        generated_at=run.forecast_generated_at,
        horizon_days=horizon,
        data_is_current=data_is_current,
        warning=(
            "Persistence baseline carries the last observed price forward. "
            + ("" if data_is_current else "Historical demonstration only. Use the dates shown, anchored to the last observation.")
        ),
        items=[
            ForecastPointResponse(
                forecast_date=date.fromisoformat(item["date"]),
                predicted_price_npr_per_kg=Decimal(
                    str(item["predicted_price_npr_per_kg"])
                ).quantize(Decimal("0.0001")),
            )
            for item in predictions
        ],
    )


@router.get("/daily")
def daily_market(day: date, db: DatabaseSession, market: str = "Kalimati"):
    """Compare dated observations with the previous market day and previously issued forecasts."""
    if day <= date.min + timedelta(days=1):
        raise HTTPException(status_code=422, detail="Choose a more recent market date")
    # Compare with the last market day before this one, so closed days do not blank the change.
    rows = db.scalars(select(PriceRecord).where(
        PriceRecord.market == market, PriceRecord.observed_on.between(day - timedelta(days=10), day)
    ).order_by(PriceRecord.observed_on)).all()
    previous = {(r.commodity, r.grade, r.unit): r for r in rows if r.observed_on < day}
    counts = {
        (name, grade, unit): count for name, grade, unit, count in db.execute(
            select(PriceRecord.commodity, PriceRecord.grade, PriceRecord.unit, func.count())
            .where(PriceRecord.market == market, PriceRecord.observed_on < day)
            .group_by(PriceRecord.commodity, PriceRecord.grade, PriceRecord.unit)
        )
    }
    cutoff = datetime.combine(day, time.min, NEPAL_TIME).astimezone(UTC)
    issued = {}
    for commodity, metrics, predicted in db.execute(
        select(ForecastRun.commodity, ModelVersion.metrics, ForecastPoint.predicted_price)
        .join(ForecastPoint, ForecastPoint.forecast_run_id == ForecastRun.id)
        .join(ModelVersion, ModelVersion.id == ForecastRun.model_version_id)
        .where(ForecastRun.market == market, ForecastPoint.forecast_date == day,
               ForecastRun.data_through_date < day, ForecastRun.forecast_generated_at < cutoff)
        .order_by(ForecastRun.forecast_generated_at.desc(), ForecastRun.id.desc())
    ):
        if metrics and "grade" in metrics:
            issued.setdefault((commodity, metrics["grade"]), predicted)
    current = PREDICTIONS.get("current")
    learned = {}
    if current is not None:
        table = current["table"]
        learned = dict(table.loc[table["date"] == pd.Timestamp(day), ["commodity", "ml"]].itertuples(index=False))
    items = []
    for record in rows:
        if record.observed_on != day:
            continue
        key = (record.commodity, record.grade, record.unit)
        prior = previous.get(key)
        actual = record.average_price
        saved = issued.get((record.commodity, record.grade))
        replay = prior.average_price if prior and counts[key] >= MIN_HISTORY else None
        items.append({
            "commodity": record.commodity, "grade": record.grade, "unit": record.unit,
            "actual": actual, "change": actual - prior.average_price if prior else None,
            "predicted": replay, "error": abs(actual - replay) if replay is not None else None,
            "issued": saved, "issued_error": abs(actual - saved) if saved is not None else None,
            "ml": _round(learned.get(record.commodity)),
            "ml_error": _round(abs(float(actual) - learned[record.commodity])) if record.commodity in learned else None,
            "source": record.source_name,
        })
    items.sort(key=lambda r: (r["change"] is None, -(r["change"] or 0), r["commodity"], r["grade"]))
    latest = db.scalar(select(func.max(PriceRecord.observed_on)).where(PriceRecord.market == market))
    return {"day": day, "latest": latest, "items": items}


def _round(value):
    return None if value is None or pd.isna(value) else round(float(value), 2)


@router.get("/predictions")
def ml_predictions(commodity: Annotated[str | None, Query(max_length=120)] = None):
    """Next-market-day predictions for every produce, and one produce's walk-forward history."""
    current = PREDICTIONS.get("current")
    if current is None:
        raise HTTPException(status_code=503, detail="Predictions are being prepared. Try again in a minute.")
    table = current["table"]
    upcoming = table[table["actual"].isna()]
    items = sorted(({
        "commodity": row.commodity, "latest": _round(row.baseline), "predicted": _round(row.ml),
        "change": _round(row.ml - row.baseline), "gbm": _round(row.gbm), "nn": _round(row.nn),
    } for row in upcoming.itertuples()), key=lambda item: -abs(item["change"]))
    result = {"next_day": current["next_day"], "data_through": current["data_through"],
              "accuracy": current["accuracy"], "items": items}
    if outlook := PREDICTIONS.get("outlook"):
        week = [{"commodity": name, "last": item["last"], "rise": item["rise"], "fall": item["fall"], **item["days"][-1]}
                for name, item in outlook["items"].items()]
        result["outlook"] = {"data_through": outlook["data_through"], "accuracy": outlook["accuracy"],
                             "week": sorted(week, key=lambda item: -max(item["rise"], item["fall"])),
                             "item": outlook["items"].get(commodity)}
    if commodity is not None:
        series = table[table["commodity"] == commodity].sort_values("date")
        result["series"] = [{
            "date": row.date.date(), "actual": _round(row.actual), "predicted": _round(row.ml),
            "nn": _round(row.nn), "baseline": _round(row.baseline),
        } for row in series.itertuples()]
    return result
