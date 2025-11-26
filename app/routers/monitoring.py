import logging
from collections import Counter
from typing import Dict

import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.core.model_loader import get_model_artifacts
from app.core.preprocessing import Preprocessor
from app.core.utils import compute_psi
from app.db.database import get_db
from app.db.models import PredictionHistory

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])
logger = logging.getLogger(__name__)

artifacts = get_model_artifacts(settings.model_path)
preprocessor = Preprocessor(artifacts["feature_order"])


def _predictions_per_day(entries) -> Dict[str, int]:
    counter = Counter()
    for e in entries:
        if e.timestamp:
            counter[e.timestamp.date().isoformat()] += 1
    return dict(counter)


@router.get("")
async def monitoring(db: Session = Depends(get_db)) -> Dict:
    try:
        entries = db.query(PredictionHistory).all()
        inputs = [e.input for e in entries]
        df = preprocessor.from_history(inputs)
        feature_stats = {}
        feature_drift = {}
        for feature in preprocessor.feature_order:
            series = df[feature].dropna() if not df.empty else pd.Series(dtype=float)
            feature_stats[feature] = {
                "mean": float(series.mean()) if not series.empty else None,
                "std": float(series.std()) if not series.empty else None,
                "min": float(series.min()) if not series.empty else None,
                "max": float(series.max()) if not series.empty else None,
            }
            edges = artifacts.get("psi_edges", {}).get(feature)
            feature_drift[feature] = compute_psi(series.values, edges) if edges else float("nan")

        class_counts = Counter(e.prediction for e in entries)
        total_preds = sum(class_counts.values()) or 1
        class_rate = {str(k): v / total_preds for k, v in class_counts.items()}
        return {
            "n_predictions": len(entries),
            "predictions_per_day": _predictions_per_day(entries),
            "class_rate": class_rate,
            "training_class_balance": artifacts.get("class_balance"),
            "feature_stats_live": feature_stats,
            "feature_drift_psi": feature_drift,
        }
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Erreur monitoring: %s", exc)
        raise HTTPException(status_code=500, detail="Impossible de calculer le monitoring")
