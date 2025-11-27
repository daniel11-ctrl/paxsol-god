from sqlalchemy import Column, String, Integer, Numeric, DateTime, ForeignKey, Float
from datetime import datetime
from app.models.database import Base

class BotPerformance(Base):
    __tablename__ = "bot_performance"
    
    bot_id = Column(String(50), primary_key=True, index=True)
    total_pnl = Column(Numeric(20, 8), default=0)
    total_trades = Column(Integer, default=0)
    winning_trades = Column(Integer, default=0)
    losing_trades = Column(Integer, default=0)
    win_rate = Column(Float, default=0.0)
    sharpe_ratio = Column(Float, default=0.0)
    max_drawdown = Column(Float, default=0.0)
    profit_factor = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)

class DailyBotSnapshot(Base):
    __tablename__ = "daily_bot_snapshots"
    
    id = Column(Integer, primary_key=True, index=True)
    bot_id = Column(String(50), ForeignKey("bot_performance.bot_id"), index=True)
    date = Column(DateTime, nullable=False)
    daily_pnl = Column(Numeric(20, 8), default=0)
    total_equity = Column(Numeric(20, 8), default=0)
    open_positions_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
