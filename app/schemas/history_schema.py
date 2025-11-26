from pydantic import BaseModel

from app.schemas.input_schema import PatientInput


class HistoryCreate(BaseModel):
    input: PatientInput
    prediction: int
    proba_survie: float
    proba_deces: float
