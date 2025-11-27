"""
Sample Data Generator for Testing
Generates realistic sample signals for testing bot deployment
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.signal import Signal
from datetime import datetime, timedelta
import random
import uuid

router = APIRouter()

SAMPLE_SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "ADAUSDT"]

@router.post("/generate-samples")
async def generate_sample_signals(
    count: int = 10,
    db: Session = Depends(get_db)
):
    """
    Generate sample trading signals for testing.
    """
    signals_created = []
    
    for i in range(count):
        symbol = random.choice(SAMPLE_SYMBOLS)
        signal_type = random.choice(["BUY", "SELL"])
        
        # Generate realistic prices based on symbol
        base_prices = {
            "BTCUSDT": 90000,
            "ETHUSDT": 3200,
            "BNBUSDT": 650,
            "SOLUSDT": 220,
            "ADAUSDT": 1.05
        }
        
        base_price = base_prices.get(symbol, 100)
        entry_price = base_price * random.uniform(0.98, 1.02)
        
        # Calculate stop loss and take profit
        if signal_type == "BUY":
            stop_loss = entry_price * 0.98  # 2% stop
            take_profit = [
                {"price": entry_price * 1.02, "percentage": 50},
                {"price": entry_price * 1.04, "percentage": 30},
                {"price": entry_price * 1.06, "percentage": 20}
            ]
        else:
            stop_loss = entry_price * 1.02
            take_profit = [
                {"price": entry_price * 0.98, "percentage": 50},
                {"price": entry_price * 0.96, "percentage": 30},
                {"price": entry_price * 0.94, "percentage": 20}
            ]
        
        # Generate signal
        signal = Signal(
            id=str(uuid.uuid4()),
            symbol=symbol,
            signal_type=signal_type,
            confidence=random.uniform(60, 95),
            risk_score=random.randint(3, 8),
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            reasoning=f"Sample {signal_type} signal for {symbol}. ML model confidence: {random.randint(60, 95)}%. Key indicators: RSI={random.randint(30, 70)}, MACD bullish, Volume spike detected.",
            created_at=datetime.utcnow() - timedelta(minutes=random.randint(0, 120)),
            model_name="XGBoost",
            win_probability=random.uniform(0.6, 0.85)
        )
        
        db.add(signal)
        signals_created.append({
            "id": signal.id,
            "symbol": signal.symbol,
            "signal_type": signal.signal_type,
            "confidence": signal.confidence
        })
    
    db.commit()
    
    return {
        "status": "success",
        "count": count,
        "signals": signals_created,
        "message": f"Generated {count} sample signals"
    }

@router.delete("/clear-samples")
async def clear_sample_signals(
    db: Session = Depends(get_db)
):
    """
    Clear all signals (use with caution!)
    """
    count = db.query(Signal).delete()
    db.commit()
    
    return {
        "status": "success",
        "deleted": count,
        "message": f"Deleted {count} signals"
    }
