from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from app.models.database import get_db
from app.api.v1.auth import get_current_user
from app.services.pairs_bot import BotConfig, create_bot, get_bot, stop_bot, get_all_bots
import logging
import asyncio

router = APIRouter()
logger = logging.getLogger(__name__)

class CreateBotRequest(BaseModel):
    name: str
    strategy: str = "pairs_trading"
    pairs: List[List[str]]  # [["BTCUSDT", "ETHUSDT"], ...]
    z_score_entry: float = 2.0
    z_score_exit: float = 0.5
    use_adaptive_threshold: bool = True

    # Momentum specific
    rsi_period: int = 14
    rsi_overbought: float = 70.0
    rsi_oversold: float = 30.0
    macd_fast: int = 12
    macd_slow: int = 26
    macd_signal: int = 9

    # Mean Reversion specific
    bb_period: int = 20
    bb_std: float = 2.0

    # Grid Trading specific
    grid_levels: int = 10
    grid_spacing_pct: float = 0.5
    grid_upper_price: float = 0.0
    grid_lower_price: float = 0.0

    # DCA specific
    dca_interval_hours: int = 24
    dca_amount: float = 100.0
    dca_price_drop_pct: float = 5.0

    # Risk management
    max_positions: int = 3
    max_capital_per_pair: float = 1000.0
    max_total_capital: float = 3000.0
    max_drawdown_pct: float = 0.10
    
    # Advanced Position Sizing
    position_sizing_method: str = "fixed" # "fixed", "kelly", "volatility", "risk_parity"
    kelly_fraction: float = 0.25
    risk_per_trade_pct: float = 0.02
    
    # Advanced Stop Loss
    stop_loss_method: str = "fixed" # "fixed", "atr", "chandelier"
    stop_loss_pct: float = 2.0
    atr_multiplier: float = 2.5
    trailing_stop_pct: float = 1.0
    move_to_breakeven_at_r: float = 1.0
    
    # Advanced Take Profit
    tp_strategy: str = "single" # "single", "scaled", "trailing"
    take_profit_pct: float = 5.0
    tp_levels: Optional[List[tuple]] = None # [(1.0, 0.25), (2.0, 0.25), (3.0, 0.5)]
    
    # Entry Filters
    require_volume_confirmation: bool = False
    min_volume_multiplier: float = 2.0
    require_trend_alignment: bool = False
    trend_timeframe: str = "4h"
    use_rsi_filter: bool = False
    min_rsi: int = 30
    max_rsi: int = 70
    use_adx_filter: bool = False
    min_adx: float = 25
    
    # Time-Based Exits
    max_hold_hours: int = 24
    trading_hours_start: str = "00:00"
    trading_hours_end: str = "23:59"
    
    # Portfolio Risk
    max_portfolio_drawdown_pct: float = 0.10
    max_correlation: float = 0.7
    max_exposure_per_asset_pct: float = 0.20
    
    circuit_breaker_losses: int = 3
    
    # Execution
    order_type: str = "limit" # "market", "limit"
    slippage_tolerance: float = 0.001
    order_timeout_seconds: int = 30
    retry_failed_orders: bool = True
    max_retries: int = 3
    enable_auto_trading: bool = False
    
    # Monitoring & Filters
    check_interval_seconds: int = 5
    min_confidence: float = 40.0
    min_win_rate: float = 60.0
    track_sharpe_ratio: bool = True
    enable_notifications: bool = True
    
    # Schedule
    trading_days: List[str] = []
    auto_restart_on_error: bool = True

@router.post("/bots/create")
async def create_trading_bot(
    request: CreateBotRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Create and start a new trading bot.
    """
    try:
        # Convert pairs to tuples
        pairs = [tuple(pair) for pair in request.pairs]
        
        # Create bot config
        # Create bot config
        config = BotConfig(
            strategy=request.strategy,
            pairs=pairs,
            z_score_entry=request.z_score_entry,
            z_score_exit=request.z_score_exit,
            use_adaptive_threshold=request.use_adaptive_threshold,
            
            # Momentum
            rsi_period=request.rsi_period,
            rsi_overbought=request.rsi_overbought,
            rsi_oversold=request.rsi_oversold,
            macd_fast=request.macd_fast,
            macd_slow=request.macd_slow,
            macd_signal=request.macd_signal,
            
            # Mean Reversion
            bb_period=request.bb_period,
            bb_std=request.bb_std,
            
            # Grid
            grid_levels=request.grid_levels,
            grid_spacing_pct=request.grid_spacing_pct,
            grid_upper_price=request.grid_upper_price,
            grid_lower_price=request.grid_lower_price,
            
            # DCA
            dca_interval_hours=request.dca_interval_hours,
            dca_amount=request.dca_amount,
            dca_price_drop_pct=request.dca_price_drop_pct,
            
            # Risk
            max_positions=request.max_positions,
            max_capital_per_pair=request.max_capital_per_pair,
            max_total_capital=request.max_total_capital,
            max_drawdown_pct=request.max_drawdown_pct,
            position_sizing_method=request.position_sizing_method,
            kelly_fraction=request.kelly_fraction,
            stop_loss_pct=request.stop_loss_pct,
            take_profit_pct=request.take_profit_pct,
            trailing_stop_pct=request.trailing_stop_pct,
            circuit_breaker_losses=request.circuit_breaker_losses,
            
            # Execution
            order_type=request.order_type,
            slippage_tolerance=request.slippage_tolerance,
            order_timeout_seconds=request.order_timeout_seconds,
            retry_failed_orders=request.retry_failed_orders,
            max_retries=request.max_retries,
            enable_auto_trading=request.enable_auto_trading,
            
            # Monitoring
            check_interval_seconds=request.check_interval_seconds,
            min_confidence=request.min_confidence,
            min_win_rate=request.min_win_rate,
            track_sharpe_ratio=request.track_sharpe_ratio,
            enable_notifications=request.enable_notifications,
            
            # Schedule
            trading_hours_start=request.trading_hours_start,
            trading_hours_end=request.trading_hours_end,
            trading_days=request.trading_days,
            auto_restart_on_error=request.auto_restart_on_error
        )
        
        # Create bot instance
        bot_id = f"{current_user.id}_{request.name}"
        bot = create_bot(bot_id, config)
        
        # Start bot in background
        asyncio.create_task(bot.start())
        
        return {
            "status": "success",
            "bot_id": bot_id,
            "message": f"Bot '{request.name}' created and started"
        }
        
    except Exception as e:
        logger.error(f"Error creating bot: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/bots/{bot_id}/status")
async def get_bot_status(
    bot_id: str,
    current_user=Depends(get_current_user)
):
    """
    Get status and statistics for a bot.
    """
    bot = get_bot(bot_id)
    
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    return bot.get_stats()

@router.post("/bots/{bot_id}/stop")
async def stop_trading_bot(
    bot_id: str,
    current_user=Depends(get_current_user)
):
    """
    Stop a running bot.
    """
    bot = get_bot(bot_id)
    
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    stop_bot(bot_id)
    
    return {
        "status": "success",
        "message": f"Bot {bot_id} stopped"
    }

@router.get("/bots/list")
async def list_bots(
    current_user=Depends(get_current_user)
):
    """
    List all active bots for the current user.
    """
    all_bots = get_all_bots()
    user_bots = {
        bot_id: bot.get_stats()
        for bot_id, bot in all_bots.items()
        if bot_id.startswith(str(current_user.id))
    }
    
    return {
        "bots": user_bots
    }

@router.get("/strategies")
async def get_available_strategies():
    """
    Get list of available trading strategies.
    """
    return {
        "strategies": [
            {
                "id": "pairs_trading",
                "name": "Pairs Trading (Statistical Arbitrage)",
                "description": "Trade cointegrated pairs using mean reversion",
                "win_rate_target": "80-90%",
                "risk_level": "Low",
                "parameters": [
                    {"name": "z_score_entry", "type": "float", "default": 2.0, "min": 1.0, "max": 3.0},
                    {"name": "z_score_exit", "type": "float", "default": 0.5, "min": 0.0, "max": 1.0},
                    {"name": "use_adaptive_threshold", "type": "boolean", "default": True}
                ]
            },
            {
                "id": "momentum",
                "name": "Momentum Trading",
                "description": "Follow strong trends with momentum indicators",
                "win_rate_target": "60-70%",
                "risk_level": "Medium",
                "parameters": [
                    {"name": "rsi_period", "type": "int", "default": 14, "min": 7, "max": 30},
                    {"name": "rsi_overbought", "type": "float", "default": 70.0, "min": 60.0, "max": 80.0},
                    {"name": "rsi_oversold", "type": "float", "default": 30.0, "min": 20.0, "max": 40.0}
                ]
            },
            {
                "id": "mean_reversion",
                "name": "Mean Reversion",
                "description": "Trade oversold/overbought conditions",
                "win_rate_target": "70-80%",
                "risk_level": "Medium",
                "parameters": [
                    {"name": "bb_period", "type": "int", "default": 20, "min": 10, "max": 50},
                    {"name": "bb_std", "type": "float", "default": 2.0, "min": 1.0, "max": 3.0}
                ]
            }
        ]
    }
