import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from app.models.performance import BotPerformance, DailyBotSnapshot
from app.models.position import Position, PositionStatus
import logging

logger = logging.getLogger(__name__)

class PerformanceService:
    def __init__(self, db: Session):
        self.db = db

    def record_trade(self, bot_id: str, pnl: float, is_win: bool):
        """
        Update bot performance stats after a trade is closed.
        """
        try:
            # Get or create performance record
            perf = self.db.query(BotPerformance).filter(BotPerformance.bot_id == bot_id).first()
            if not perf:
                perf = BotPerformance(
                    bot_id=bot_id,
                    total_pnl=0,
                    total_trades=0,
                    winning_trades=0,
                    losing_trades=0,
                    win_rate=0.0,
                    sharpe_ratio=0.0,
                    max_drawdown=0.0,
                    profit_factor=0.0
                )
                self.db.add(perf)
            
            # Update basic stats
            perf.total_pnl = float(perf.total_pnl) + pnl
            perf.total_trades += 1
            if is_win:
                perf.winning_trades += 1
            else:
                perf.losing_trades += 1
            
            # Recalculate derived metrics
            if perf.total_trades > 0:
                perf.win_rate = (perf.winning_trades / perf.total_trades) * 100
                
                # Calculate Profit Factor (Gross Win / Gross Loss)
                # This requires querying all trades, which might be expensive. 
                # For now, we'll approximate or skip if we don't store gross wins/losses separately.
                # Let's just update profit factor if we have the data, otherwise 0.
                pass

            # Update daily snapshot
            self._update_daily_snapshot(bot_id, pnl)
            
            perf.last_updated = datetime.utcnow()
            self.db.commit()
            
        except Exception as e:
            logger.error(f"Error recording trade performance: {e}")
            self.db.rollback()

    def _update_daily_snapshot(self, bot_id: str, pnl: float):
        """
        Update the daily snapshot for the bot.
        """
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        snapshot = self.db.query(DailyBotSnapshot).filter(
            DailyBotSnapshot.bot_id == bot_id,
            DailyBotSnapshot.date == today
        ).first()
        
        if not snapshot:
            # Get yesterday's equity to start
            yesterday = today - timedelta(days=1)
            last_snapshot = self.db.query(DailyBotSnapshot).filter(
                DailyBotSnapshot.bot_id == bot_id,
                DailyBotSnapshot.date == yesterday
            ).first()
            
            start_equity = last_snapshot.total_equity if last_snapshot else 0
            
            snapshot = DailyBotSnapshot(
                bot_id=bot_id,
                date=today,
                total_equity=start_equity,
                daily_pnl=0,
                open_positions_count=0
            )
            self.db.add(snapshot)
        
        snapshot.daily_pnl = float(snapshot.daily_pnl) + pnl
        snapshot.total_equity = float(snapshot.total_equity) + pnl

    def calculate_sharpe_ratio(self, bot_id: str, risk_free_rate: float = 0.02) -> float:
        """
        Calculate Sharpe Ratio based on daily P&L.
        """
        snapshots = self.db.query(DailyBotSnapshot).filter(
            DailyBotSnapshot.bot_id == bot_id
        ).order_by(DailyBotSnapshot.date).all()
        
        if len(snapshots) < 2:
            return 0.0
            
        daily_returns = []
        for i in range(1, len(snapshots)):
            prev_equity = float(snapshots[i-1].total_equity)
            if prev_equity > 0:
                ret = (float(snapshots[i].total_equity) - prev_equity) / prev_equity
                daily_returns.append(ret)
        
        if not daily_returns:
            return 0.0
            
        returns_series = pd.Series(daily_returns)
        mean_return = returns_series.mean()
        std_return = returns_series.std()
        
        if std_return == 0:
            return 0.0
            
        # Annualized Sharpe Ratio (assuming 365 trading days for crypto)
        sharpe = (mean_return - (risk_free_rate / 365)) / std_return * np.sqrt(365)
        return float(sharpe)

    def update_risk_metrics(self, bot_id: str):
        """
        Recalculate and update complex risk metrics (Sharpe, Drawdown).
        Should be called periodically, not on every trade.
        """
        try:
            perf = self.db.query(BotPerformance).filter(BotPerformance.bot_id == bot_id).first()
            if not perf:
                return

            # Sharpe Ratio
            perf.sharpe_ratio = self.calculate_sharpe_ratio(bot_id)
            
            # Max Drawdown
            perf.max_drawdown = self.calculate_max_drawdown(bot_id)
            
            self.db.commit()
        except Exception as e:
            logger.error(f"Error updating risk metrics: {e}")

    def calculate_max_drawdown(self, bot_id: str) -> float:
        """
        Calculate Max Drawdown from equity curve.
        """
        snapshots = self.db.query(DailyBotSnapshot).filter(
            DailyBotSnapshot.bot_id == bot_id
        ).order_by(DailyBotSnapshot.date).all()
        
        if not snapshots:
            return 0.0
            
        equity_curve = [float(s.total_equity) for s in snapshots]
        if not equity_curve:
            return 0.0
            
        peak = equity_curve[0]
        max_dd = 0.0
        
        for value in equity_curve:
            if value > peak:
                peak = value
            
            if peak > 0:
                dd = (peak - value) / peak
                if dd > max_dd:
                    max_dd = dd
                    
        return float(max_dd * 100) # Return as percentage

    def get_bot_stats(self, bot_id: str) -> Dict:
        """
        Get comprehensive stats for a bot.
        """
        perf = self.db.query(BotPerformance).filter(BotPerformance.bot_id == bot_id).first()
        if not perf:
            return {}
            
        return {
            "total_pnl": float(perf.total_pnl),
            "total_trades": perf.total_trades,
            "win_rate": perf.win_rate,
            "sharpe_ratio": perf.sharpe_ratio,
            "max_drawdown": perf.max_drawdown,
            "profit_factor": perf.profit_factor
        }

    def get_equity_curve(self, bot_id: str) -> List[Dict]:
        """
        Get equity curve data for charting.
        """
        snapshots = self.db.query(DailyBotSnapshot).filter(
            DailyBotSnapshot.bot_id == bot_id
        ).order_by(DailyBotSnapshot.date).all()
        
        return [
            {
                "date": s.date.isoformat(),
                "equity": float(s.total_equity),
                "pnl": float(s.daily_pnl)
            }
            for s in snapshots
        ]
