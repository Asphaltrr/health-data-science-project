import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import PredictionHistory
from app.schemas.history_schema import HistoryCreate

router = APIRouter(prefix="/history", tags=["History"])
logger = logging.getLogger(__name__)


@router.get("")
async def list_history(db: Session = Depends(get_db)) -> List[dict]:
    try:
        entries = (
            db.query(PredictionHistory)
            .order_by(desc(PredictionHistory.timestamp))
            .limit(50)
            .all()
        )
        return [entry.to_dict() for entry in entries]
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Erreur récupération historique: %s", exc)
        raise HTTPException(status_code=500, detail="Impossible de lire l'historique")


@router.post("")
async def add_history(payload: HistoryCreate, db: Session = Depends(get_db)) -> dict:
    try:
        record = PredictionHistory(
            input=payload.input.dict(),
            prediction=payload.prediction,
            proba_survie=payload.proba_survie,
            proba_deces=payload.proba_deces,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        logger.info("Ajout entrée historique id=%s", record.id)
        return record.to_dict()
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Erreur d'insertion historique: %s", exc)
        raise HTTPException(status_code=500, detail="Impossible d'ajouter l'historique")
