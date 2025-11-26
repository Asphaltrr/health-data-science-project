from typing import Optional

from pydantic import BaseModel, Field, validator


class PatientInput(BaseModel):
    age: Optional[float] = Field(None, ge=0, description="Age du patient")
    gender: Optional[int] = Field(None, description="1=femme, 2=homme")
    steroid: Optional[float] = None
    antivirals: Optional[float] = None
    fatigue: Optional[float] = None
    malaise: Optional[float] = None
    anorexia: Optional[float] = None
    liverBig: Optional[float] = None
    liverFirm: Optional[float] = None
    spleen: Optional[float] = None
    spiders: Optional[float] = None
    ascites: Optional[float] = None
    varices: Optional[float] = None
    bili: Optional[float] = None
    alk: Optional[float] = None
    sgot: Optional[float] = None
    albu: Optional[float] = None
    protime: Optional[float] = None
    histology: Optional[float] = None

    @validator(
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
        pre=True,
    )
    def binary_like(cls, v):
        if v is None or v == "":
            return None
        try:
            v_num = int(v)
        except (ValueError, TypeError):
            raise ValueError(f"Valeur {v} non convertible en entier binaire")
        allowed = {0, 1, 2}
        if v_num not in allowed:
            raise ValueError(f"Valeur {v} hors domaine {allowed}")
        return v_num

    class Config:
        schema_extra = {
            "example": {
                "age": 45,
                "gender": 1,
                "steroid": 1,
                "antivirals": 2,
                "fatigue": 2,
                "malaise": 2,
                "anorexia": 2,
                "liverBig": 2,
                "liverFirm": 2,
                "spleen": 2,
                "spiders": 2,
                "ascites": 2,
                "varices": 2,
                "bili": 1.2,
                "alk": 85,
                "sgot": 18,
                "albu": 4.0,
                "protime": 70.0,
                "histology": 1,
            }
        }
