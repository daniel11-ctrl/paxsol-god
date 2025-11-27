from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.api.v1.auth import get_current_user
from app.services.trade_executor import TradeExecutor
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class PairsTradeRequest(BaseModel):
    symbol_a: str
    symbol_b: str
    signal: str  # "LONG_SPREAD" or "SHORT_SPREAD"
    beta: float
    capital: float
    slippage_tolerance: float = 0.001

class ClosePairsRequest(BaseModel):
    symbol_a: str
    symbol_b: str
    quantity_a: float
    quantity_b: float
    original_signal: str

@router.post("/pairs/execute")
async def execute_pairs_trade(
    request: PairsTradeRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Execute a pairs trading order with simultaneous Long + Short positions.
    """
    try:
        executor = TradeExecutor()
        
        result = executor.execute_pairs_trade(
            symbol_a=request.symbol_a,
            symbol_b=request.symbol_b,
            signal=request.signal,
            beta=request.beta,
            capital=request.capital,
            slippage_tolerance=request.slippage_tolerance
        )
        
        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error executing pairs trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pairs/close")
async def close_pairs_position(
    request: ClosePairsRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Close an existing pairs trading position.
    """
    try:
        executor = TradeExecutor()
        
        result = executor.close_pairs_position(
            symbol_a=request.symbol_a,
            symbol_b=request.symbol_b,
            quantity_a=request.quantity_a,
            quantity_b=request.quantity_b,
            original_signal=request.original_signal
        )
        
        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error closing pairs position: {e}")
        raise HTTPException(status_code=500, detail=str(e))
