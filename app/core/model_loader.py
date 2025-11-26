from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
from functools import lru_cache
import shap
from sklearn.base import BaseEstimator
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)


class ModelArtifacts(Dict[str, Any]):
    model: Pipeline
    feature_order: list
    medians: Dict[str, float]
    psi_edges: Dict[str, list]
    class_balance: Dict[Any, float]
    background: Any
    trained_at: str


def _build_explainer(pipeline: Pipeline, background) -> shap.Explainer:
    estimator: BaseEstimator = pipeline.named_steps.get("model", pipeline)
    try:
        explainer = shap.TreeExplainer(estimator, background)
    except Exception as exc:  # pylint: disable=broad-except
        logger.warning("SHAP TreeExplainer fallback to KernelExplainer: %s", exc)
        explainer = shap.KernelExplainer(estimator.predict_proba, background)
    return explainer


def load_model(path: str) -> ModelArtifacts:
    model_path = Path(path)
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found at {model_path.resolve()}")

    artifacts: ModelArtifacts = joblib.load(model_path)
    pipeline: Pipeline = artifacts["model"]
    background = artifacts.get("background")
    explainer = _build_explainer(pipeline, background)
    artifacts["explainer"] = explainer
    artifacts["imputer"] = pipeline.named_steps.get("imputer")
    logger.info("Model loaded from %s", model_path)
    return artifacts


@lru_cache()
def get_model_artifacts(path: str) -> ModelArtifacts:
    return load_model(path)
