import pytest
from app.services.performance_service import PerformanceService
from app.models.database import SessionLocal
from app.models.performance import BotPerformance, DailyBotSnapshot
from datetime import datetime

def test_performance_tracking():
    db = SessionLocal()
    try:
        bot_id = "test_bot_perf"
        service = PerformanceService(db)
        
        # Clean up existing data
        db.query(BotPerformance).filter(BotPerformance.bot_id == bot_id).delete()
        db.query(DailyBotSnapshot).filter(DailyBotSnapshot.bot_id == bot_id).delete()
        db.commit()
        
        print(f"Testing performance tracking for {bot_id}...")
        
        # 1. Record a winning trade (+100)
        print("Recording winning trade (+100)...")
        service.record_trade(bot_id, 100.0, is_win=True)
        
        stats = service.get_bot_stats(bot_id)
        assert stats["total_pnl"] == 100.0
        assert stats["total_trades"] == 1
        assert stats["win_rate"] == 100.0
        print("✅ Win recorded correctly")
        
        # 2. Record a losing trade (-50)
        print("Recording losing trade (-50)...")
        service.record_trade(bot_id, -50.0, is_win=False)
        
        stats = service.get_bot_stats(bot_id)
        assert stats["total_pnl"] == 50.0  # 100 - 50
        assert stats["total_trades"] == 2
        assert stats["win_rate"] == 50.0   # 1 win / 2 trades
        print("✅ Loss recorded correctly")
        
        # 3. Check Equity Curve
        curve = service.get_equity_curve(bot_id)
        assert len(curve) == 1 # Should have 1 snapshot for today
        assert curve[0]["equity"] == 50.0
        print("✅ Equity curve updated correctly")
        
        print("🎉 Performance tracking verified successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        raise
    finally:
        # Cleanup
        db.query(BotPerformance).filter(BotPerformance.bot_id == bot_id).delete()
        db.query(DailyBotSnapshot).filter(DailyBotSnapshot.bot_id == bot_id).delete()
        db.commit()
        db.close()

if __name__ == "__main__":
    test_performance_tracking()
