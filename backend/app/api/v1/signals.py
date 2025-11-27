from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.database import get_db
from app.models.signal import Signal
from app.services.signal_service import SignalService
from pydantic import BaseModel

router = APIRouter()


class SignalResponse(BaseModel):
    id: str
    symbol: str
    signal_type: str
    confidence: float
    risk_score: int
    win_probability: Optional[float]
    entry_price: Optional[float]
    stop_loss: Optional[float]
    take_profit: Optional[list]  # Array of {price, percentage}
    reasoning: Optional[str]
    indicators: Optional[dict]
    features: Optional[dict]
    model_metadata: Optional[dict]
    profit_ratio: Optional[float]
    kelly_fraction: Optional[float]
    created_at: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[SignalResponse])
async def get_signals(
    limit: int = 50,
    symbol: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get recent trading signals"""
    service = SignalService(db)
    signals = service.get_signals(limit=limit, symbol=symbol)
    return [signal.to_dict() for signal in signals]


@router.get("/{signal_id}", response_model=SignalResponse)
async def get_signal(
    signal_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific signal by ID"""
    service = SignalService(db)
    signal = service.get_signal(signal_id)
    if not signal:
        raise HTTPException(status_code=404, detail="Signal not found")
    return signal.to_dict()


@router.post("/generate/{symbol}")
async def generate_signal(
    symbol: str,
    db: Session = Depends(get_db)
):
    """Generate a new signal for a symbol"""
    service = SignalService(db)
    signal = service.generate_and_save_signal(symbol.upper())
    
    if not signal:
        raise HTTPException(status_code=400, detail="Could not generate signal")
    
    return signal.to_dict()

