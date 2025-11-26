import logging
from typing import Dict, List

import numpy as np
from fastapi import APIRouter, HTTPException

from app.config import settings
from app.core.model_loader import get_model_artifacts
from app.core.preprocessing import Preprocessor
from app.schemas.input_schema import PatientInput

router = APIRouter(prefix="/explain", tags=["Explainability"])
logger = logging.getLogger(__name__)

artifacts = get_model_artifacts(settings.model_path)
preprocessor = Preprocessor(artifacts["feature_order"])


def _extract_shap(shap_values, class_idx: int) -> np.ndarray:
    if isinstance(shap_values, list):
        return np.array(shap_values[class_idx])
    arr = getattr(shap_values, "values", shap_values)
    return np.array(arr)


@router.post("")
async def explain(patient: PatientInput) -> Dict:
    try:
        df = preprocessor.transform(patient)
        prediction = int(artifacts["model"].predict(df)[0])
        imputed = artifacts["imputer"].transform(df)
        shap_values = artifacts["explainer"].shap_values(imputed)
        shap_for_class = _extract_shap(shap_values, prediction)
        shap_vec = np.asarray(shap_for_class, dtype=float)
        if shap_vec.ndim > 1:
            shap_vec = shap_vec[0]
        shap_vec = shap_vec.reshape(-1)
        base_value = (
            artifacts["explainer"].expected_value[prediction]
            if isinstance(artifacts["explainer"].expected_value, (list, np.ndarray))
            else artifacts["explainer"].expected_value
        )
        contributions = {
            feature: float(shap_vec[idx]) for idx, feature in enumerate(preprocessor.feature_order)
        }
        top_idx = np.argsort(np.abs(shap_vec))[::-1][:5]
        top_features = [
            preprocessor.feature_order[i]
            for i in top_idx
            if isinstance(i, (int, np.integer)) and 0 <= int(i) < len(preprocessor.feature_order)
        ]
        return {
            "prediction": prediction,
            "base_value": float(base_value),
            "contributions": contributions,
            "top_features": top_features,
        }
    except HTTPException:
        raise
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Erreur d'explication: %s", exc)
        raise HTTPException(status_code=500, detail="Impossible de générer l'explication")
