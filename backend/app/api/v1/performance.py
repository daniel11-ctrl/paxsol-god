from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, List
from app.models.database import get_db
from app.api.v1.auth import get_current_user
from app.services.performance_service import PerformanceService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/performance/{bot_id}/stats")
async def get_bot_stats(
    bot_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get aggregate performance stats for a bot.
    """
    try:
        service = PerformanceService(db)
        stats = service.get_bot_stats(bot_id)
        return stats
    except Exception as e:
        logger.error(f"Error fetching bot stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance/{bot_id}/equity")
async def get_equity_curve(
    bot_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get equity curve data for charting.
    """
    try:
        service = PerformanceService(db)
        data = service.get_equity_curve(bot_id)
        return data
    except Exception as e:
        logger.error(f"Error fetching equity curve: {e}")
        raise HTTPException(status_code=500, detail=str(e))
