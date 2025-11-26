import logging

from fastapi import APIRouter

from app.config import settings
from app.core.model_loader import get_model_artifacts
from app.core.preprocessing import Preprocessor
from app.core.utils import measure_latency
from app.schemas.input_schema import PatientInput

router = APIRouter(prefix="/healthcheck", tags=["Healthcheck"])
logger = logging.getLogger(__name__)

artifacts = get_model_artifacts(settings.model_path)
preprocessor = Preprocessor(artifacts["feature_order"])


@router.get("")
async def health() -> dict:
    loaded = artifacts is not None and "model" in artifacts
    latency_ms = None
    if loaded:
        try:
            example = PatientInput(**{feat: artifacts["medians"][feat] for feat in preprocessor.feature_order})
            df = preprocessor.transform(example)
            latency_ms = measure_latency(artifacts["model"].predict_proba, df)
        except Exception as exc:  # pylint: disable=broad-except
            logger.warning("Healthcheck latency measure failed: %s", exc)
    return {
        "status": "ok" if loaded else "error",
        "model_loaded": loaded,
        "latency_ms": None if latency_ms is None else round(latency_ms, 3),
    }
