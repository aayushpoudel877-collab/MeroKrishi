"""Crop recommendation model training and ranked inference."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


@dataclass
class TrainingResult:
    model: Any
    metrics: dict[str, Any]


def _score_model(model: Any, x_test: pd.DataFrame, y_test: pd.Series) -> dict[str, Any]:
    predicted = model.predict(x_test)
    return {
        "accuracy": float(accuracy_score(y_test, predicted)),
        "precision_macro": float(precision_score(y_test, predicted, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(y_test, predicted, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(y_test, predicted, average="macro", zero_division=0)),
        "confusion_matrix": confusion_matrix(y_test, predicted).tolist(),
        "class_order": model.classes_.tolist(),
    }


def train_crop_model(
    data: pd.DataFrame,
    random_state: int = 42,
    n_estimators: int = 200,
    cv_folds: int = 5,
) -> TrainingResult:
    if cv_folds < 2:
        raise ValueError("cv_folds must be at least 2")
    if data["label"].value_counts().min() < cv_folds:
        raise ValueError("Each class must have at least cv_folds records")

    x = data.loc[:, FEATURES]
    y = data["label"]
    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        stratify=y,
        random_state=random_state,
    )

    baseline = DecisionTreeClassifier(random_state=random_state)
    baseline.fit(x_train, y_train)
    baseline_metrics = _score_model(baseline, x_test, y_test)

    model = RandomForestClassifier(
        n_estimators=n_estimators,
        random_state=random_state,
        class_weight="balanced",
        n_jobs=-1,
    )
    cv_scores = cross_val_score(
        model,
        x_train,
        y_train,
        cv=cv_folds,
        scoring="f1_macro",
        n_jobs=1,
    )
    model.fit(x_train, y_train)
    metrics = {
        "dataset_rows": int(len(data)),
        "class_count": int(y.nunique()),
        "random_state": random_state,
        "test_size": 0.2,
        "cv_folds_on_training_set": cv_folds,
        "random_forest": _score_model(model, x_test, y_test),
        "decision_tree_baseline": baseline_metrics,
        "random_forest_cv_macro_f1_mean": float(np.mean(cv_scores)),
        "random_forest_cv_macro_f1_std": float(np.std(cv_scores)),
        "note": "Random Forest class probabilities are uncalibrated model scores, not calibrated confidence.",
    }
    return TrainingResult(model=model, metrics=metrics)


def rank_crops(model: Any, features: dict[str, float], top_n: int = 3) -> list[dict[str, float | str]]:
    if not 1 <= top_n <= 3:
        raise ValueError("top_n must be between 1 and 3")
    values = pd.DataFrame([[features[name] for name in FEATURES]], columns=FEATURES)
    probabilities = model.predict_proba(values)[0]
    ranked = np.argsort(probabilities)[::-1][:top_n]
    return [
        {"crop": str(model.classes_[index]), "score": float(probabilities[index])}
        for index in ranked
    ]


def save_training_result(result: TrainingResult, output_dir: str | Path) -> None:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    joblib.dump(result.model, destination / "crop_recommendation.joblib")
    with (destination / "crop_metrics.json").open("w", encoding="utf-8") as file:
        json.dump(result.metrics, file, indent=2, ensure_ascii=False)
