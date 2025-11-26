from typing import List

from pydantic import BaseModel


class PredictionResult(BaseModel):
    prediction: int
    proba_survie: float
    proba_deces: float
    top_features: List[str]

    class Config:
        schema_extra = {
            "example": {
                "prediction": 1,
                "proba_survie": 0.82,
                "proba_deces": 0.18,
                "top_features": ["bili", "protime", "age"],
            }
        }
