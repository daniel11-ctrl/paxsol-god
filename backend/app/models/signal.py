from sqlalchemy import Column, String, Integer, Numeric, Text, DateTime, JSON
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON
from datetime import datetime
import uuid
import enum
from app.models.database import Base


class SignalType(str, enum.Enum):
    BUY = "BUY"
    SELL = "SELL"


class Signal(Base):
    __tablename__ = "signals"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    symbol = Column(String(20), nullable=False, index=True)
    signal_type = Column(String(10), nullable=False)
    confidence = Column(Numeric(5, 2), nullable=False)  # 0-100
    risk_score = Column(Integer, nullable=False)  # 1-10
    win_probability = Column(Numeric(5, 4))
    entry_price = Column(Numeric(20, 8))
    stop_loss = Column(Numeric(20, 8))
    take_profit = Column(SQLiteJSON)  # Array of {price, percentage}
    reasoning = Column(Text)
    indicators = Column(SQLiteJSON)  # Store indicator values
    features = Column(SQLiteJSON)
    model_metadata = Column(SQLiteJSON)
    profit_ratio = Column(Numeric(10, 4))
    kelly_fraction = Column(Numeric(6, 4))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "symbol": self.symbol,
            "signal_type": self.signal_type,
            "confidence": float(self.confidence),
            "risk_score": self.risk_score,
            "win_probability": float(self.win_probability) if self.win_probability is not None else None,
            "entry_price": float(self.entry_price) if self.entry_price else None,
            "stop_loss": float(self.stop_loss) if self.stop_loss else None,
            "take_profit": self.take_profit,
            "reasoning": self.reasoning,
            "indicators": self.indicators,
            "features": self.features,
            "model_metadata": self.model_metadata,
            "profit_ratio": float(self.profit_ratio) if self.profit_ratio is not None else None,
            "kelly_fraction": float(self.kelly_fraction) if self.kelly_fraction is not None else None,
            "created_at": self.created_at.isoformat()
        }

