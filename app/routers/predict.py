import logging
from typing import List

import numpy as np
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.core.model_loader import get_model_artifacts
from app.core.preprocessing import Preprocessor
from app.db.database import get_db
from app.db.models import PredictionHistory
from app.schemas.input_schema import PatientInput
from app.schemas.prediction_schema import PredictionResult

router = APIRouter(prefix="/predict", tags=["Prediction"])
logger = logging.getLogger(__name__)

artifacts = get_model_artifacts(settings.model_path)
preprocessor = Preprocessor(artifacts["feature_order"])


def _top_features(shap_values, feature_order: List[str], top_k: int = 3) -> List[str]:
    """
    Extract top contributing features from SHAP outputs across versions (list, array, or Explanation).
    """
    # Multi-class list: pick class 1 (survival) if available else first
    if isinstance(shap_values, list):
        arr = shap_values[1 if len(shap_values) > 1 else 0]
    else:
        arr = getattr(shap_values, "values", shap_values)

    arr = np.asarray(arr, dtype=float)

    # Ensure 1D vector of feature contributions
    if arr.ndim > 1:
        shap_row = arr[0]
    else:
        shap_row = arr

    shap_row = np.asarray(shap_row, dtype=float).reshape(-1)

    indices = np.argsort(np.abs(shap_row)).astype(int)[::-1][:top_k]
    return [feature_order[int(i)] for i in indices if i < len(feature_order)]


@router.post("", response_model=PredictionResult)
async def predict(patient: PatientInput, db: Session = Depends(get_db)) -> PredictionResult:
    try:
        df = preprocessor.transform(patient)
        proba = artifacts["model"].predict_proba(df)[0]
        classes = list(artifacts["model"].classes_)
        # Align class probabilities
        if len(classes) == 2:
            idx_survival = classes.index(1)
            idx_death = classes.index(0)
        else:
            idx_survival, idx_death = 1, 0
        proba_survie = float(proba[idx_survival])
        proba_deces = float(proba[idx_death])
        predicted_class = int(artifacts["model"].predict(df)[0])

        # SHAP explainability
        imputed = artifacts["imputer"].transform(df)
        shap_values = artifacts["explainer"].shap_values(imputed)
        top_feats = _top_features(shap_values, preprocessor.feature_order)

        payload = {
            col: (None if np.isnan(val) else float(val))
            for col, val in df.iloc[0].to_dict().items()
        }

        record = PredictionHistory(
            input=payload,
            prediction=predicted_class,
            proba_survie=proba_survie,
            proba_deces=proba_deces,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        logger.info(
            "Prediction id=%s class=%s proba_survie=%.3f", record.id, predicted_class, proba_survie
        )
        return PredictionResult(
            prediction=predicted_class,
            proba_survie=proba_survie,
            proba_deces=proba_deces,
            top_features=top_feats,
        )
    except HTTPException:
        raise
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Erreur lors de la prédiction: %s", exc)
        raise HTTPException(status_code=500, detail="Erreur lors de la prédiction")
