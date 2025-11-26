from datetime import datetime
from typing import Any, Dict

from sqlalchemy import Column, DateTime, Float, Integer, JSON, String

from app.db.database import Base


class PredictionHistory(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    input = Column(JSON, nullable=False)
    prediction = Column(Integer, nullable=False)
    proba_survie = Column(Float, nullable=False)
    proba_deces = Column(Float, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "input": self.input,
            "prediction": self.prediction,
            "proba_survie": self.proba_survie,
            "proba_deces": self.proba_deces,
        }
