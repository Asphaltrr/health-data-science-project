from __future__ import annotations

import logging
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd

from app.schemas.input_schema import PatientInput

logger = logging.getLogger(__name__)

FEATURE_ORDER: List[str] = [
    "age",
    "gender",
    "steroid",
    "antivirals",
    "fatigue",
    "malaise",
    "anorexia",
    "liverBig",
    "liverFirm",
    "spleen",
    "spiders",
    "ascites",
    "varices",
    "bili",
    "alk",
    "sgot",
    "albu",
    "protime",
    "histology",
]

BINARY_LIKE_FEATURES = {
    "gender",
    "steroid",
    "antivirals",
    "fatigue",
    "malaise",
    "anorexia",
    "liverBig",
    "liverFirm",
    "spleen",
    "spiders",
    "ascites",
    "varices",
    "histology",
}


class Preprocessor:
    def __init__(self, feature_order: Sequence[str] = FEATURE_ORDER):
        self.feature_order = list(feature_order)

    def _validate_categories(self, payload: Dict[str, float]) -> None:
        for feature in BINARY_LIKE_FEATURES:
            value = payload.get(feature)
            if value is None:
                continue
            if value not in {0, 1, 2}:
                raise ValueError(f"Feature {feature} accepte les valeurs 0/1/2, reçu {value}")

    def _as_dataframe(self, payload: Dict[str, float]) -> pd.DataFrame:
        df = pd.DataFrame([payload], columns=self.feature_order)
        df = df.replace({None: np.nan})
        df = df.apply(pd.to_numeric, errors="coerce")
        return df

    def transform(self, patient: PatientInput) -> pd.DataFrame:
        data = {feature: getattr(patient, feature) for feature in self.feature_order}
        self._validate_categories(data)
        return self._as_dataframe(data)

    def from_history(self, records: List[Dict]) -> pd.DataFrame:
        if not records:
            return pd.DataFrame(columns=self.feature_order)
        formatted = []
        for rec in records:
            payload = {feat: rec.get(feat) for feat in self.feature_order}
            formatted.append(payload)
        df = pd.DataFrame(formatted, columns=self.feature_order)
        df = df.apply(pd.to_numeric, errors="coerce")
        return df
