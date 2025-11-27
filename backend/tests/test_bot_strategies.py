import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.pairs_bot import get_bot, stop_bot

client = TestClient(app)

def test_create_momentum_bot():
    # Mock user authentication (this might require more setup depending on auth implementation)
    # For now, we'll assume we can hit the endpoint if we mock the dependency or use a valid token
    # But since we don't have a token easily, we might need to test the service directly or mock the auth dependency.
    
    # Let's test the service layer directly first to avoid auth complexity in this quick script
    from app.services.pairs_bot import create_bot, BotConfig
    
    config = BotConfig(
        strategy="momentum",
        pairs=[("BTCUSDT", None)],
        rsi_period=14,
        rsi_overbought=70,
        rsi_oversold=30,
        macd_fast=12,
        macd_slow=26,
        macd_signal=9,
        max_capital_per_pair=100.0,
        enable_auto_trading=False
    )
    
    bot_id = "test_momentum_bot"
    bot = create_bot(bot_id, config)
    
    assert bot.config.strategy == "momentum"
    assert bot.strategy.__class__.__name__ == "MomentumStrategy"
    assert bot.strategy.rsi_period == 14
    
    print("✅ Momentum Bot created successfully with correct strategy")
    
    # Clean up
    stop_bot(bot_id)

def test_create_mean_reversion_bot():
    from app.services.pairs_bot import create_bot, BotConfig
    
    config = BotConfig(
        strategy="mean_reversion",
        pairs=[("ETHUSDT", None)],
        bb_period=20,
        bb_std=2.0,
        max_capital_per_pair=100.0,
        enable_auto_trading=False
    )
    
    bot_id = "test_mean_reversion_bot"
    bot = create_bot(bot_id, config)
    
    assert bot.config.strategy == "mean_reversion"
    assert bot.strategy.__class__.__name__ == "MeanReversionStrategy"
    assert bot.strategy.bb_period == 20
    
    print("✅ Mean Reversion Bot created successfully with correct strategy")
    
    # Clean up
    stop_bot(bot_id)

if __name__ == "__main__":
    try:
        test_create_momentum_bot()
        test_create_mean_reversion_bot()
        print("🎉 All strategy creation tests passed!")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
