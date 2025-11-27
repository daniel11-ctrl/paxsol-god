from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from app.models.signal import Signal
from app.signal_generator.engine import SignalEngine
from app.signal_generator.data_collectors.price_collector import PriceCollector
from app.config import settings


class SignalService:
    """Service for managing signals"""
    
    def __init__(self, db: Session):
        self.db = db
        self.price_collector = PriceCollector(
            api_key=settings.BINANCE_API_KEY,
            api_secret=settings.BINANCE_API_SECRET
        )
        self.signal_engine = SignalEngine(self.price_collector)
    
    def generate_and_save_signal(self, symbol: str) -> Optional[Signal]:
        """Generate a new signal and save it to database"""
        signal_data = self.signal_engine.generate_signal(symbol)
        
        if not signal_data:
            return None
        
        signal = Signal(
            symbol=signal_data['symbol'],
            signal_type=signal_data['signal_type'],
            confidence=signal_data['confidence'],
            risk_score=signal_data['risk_score'],
            win_probability=signal_data.get('win_probability'),
            entry_price=signal_data['entry_price'],
            stop_loss=signal_data['stop_loss'],
            take_profit=signal_data['take_profit'],
            reasoning=signal_data['reasoning'],
            indicators=signal_data['indicators'],
            features=signal_data.get('features'),
            model_metadata=signal_data.get('model_metadata'),
            profit_ratio=signal_data.get('profit_ratio'),
            kelly_fraction=signal_data.get('kelly_fraction'),
        )
        
        self.db.add(signal)
        self.db.commit()
        self.db.refresh(signal)
        
        return signal
    
    def get_signals(self, limit: int = 50, symbol: Optional[str] = None) -> List[Signal]:
        """Get recent signals"""
        query = self.db.query(Signal)
        
        if symbol:
            query = query.filter(Signal.symbol == symbol)
        
        return query.order_by(desc(Signal.created_at)).limit(limit).all()
    
    def get_signal(self, signal_id: str) -> Optional[Signal]:
        """Get a specific signal by ID"""
        return self.db.query(Signal).filter(Signal.id == signal_id).first()

