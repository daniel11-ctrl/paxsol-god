from sqlalchemy import Column, String, Integer, Numeric, DateTime, ForeignKey, Enum
from datetime import datetime
import uuid
import enum
from app.models.database import Base


class PositionStatus(str, enum.Enum):
    OPEN = "open"
    CLOSED = "closed"


class Position(Base):
    __tablename__ = "positions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    signal_id = Column(String(36), ForeignKey("signals.id"), nullable=True)
    symbol = Column(String(20), nullable=False)
    entry_price = Column(Numeric(20, 8), nullable=False)
    quantity = Column(Numeric(20, 8), nullable=False)
    stop_loss = Column(Numeric(20, 8))
    take_profit = Column(Numeric(20, 8))
    status = Column(Enum(PositionStatus), default=PositionStatus.OPEN)
    pnl = Column(Numeric(20, 8), default=0)
    closed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

