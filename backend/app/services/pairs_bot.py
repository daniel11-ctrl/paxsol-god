"""
Automated Pairs Trading Bot
Monitors pairs and executes trades automatically based on signals.
"""
import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass
from app.signal_generator.strategies.pairs_trading import PairsTradingStrategy
from app.signal_generator.market_data import MarketDataAggregator
from app.services.trade_executor import TradeExecutor
from app.services.risk_manager import get_risk_manager
from app.services.binance_websocket import get_websocket_manager

logger = logging.getLogger(__name__)

# ... (BotConfig class remains same) ...

@dataclass
class BotConfig:
    """Configuration for pairs trading bot."""
    # Strategy selection
    strategy: str = "pairs_trading"  # "pairs_trading", "momentum", "mean_reversion", "grid_trading", "dca"
    
    # Pairs trading specific
    pairs: List[tuple] = None  # [(symbol_a, symbol_b), ...]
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
    tp_levels: List[tuple] = None # [(1.0, 0.25), (2.0, 0.25), (3.0, 0.5)]
    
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
    enable_auto_trading: bool = False  # Safety switch
    
    # Monitoring & Filters
    check_interval_seconds: int = 5
    min_confidence: float = 40.0
    min_win_rate: float = 60.0
    track_sharpe_ratio: bool = True
    enable_notifications: bool = True

    # Schedule
    trading_days: List[str] = None # ["mon", "tue", ...]
    auto_restart_on_error: bool = True





class PairsTradingBot:
    """
    Automated trading bot supporting multiple strategies.
    """
    
    def __init__(self, config: BotConfig):
        self.config = config
        self.strategy = self._get_strategy(config)
        self.market_data = MarketDataAggregator()
        self.executor = TradeExecutor()
        self.risk_manager = get_risk_manager()
        self.ws_manager = get_websocket_manager()
        
        self.running = False
        self.stats = {
            "total_trades": 0,
            "winning_trades": 0,
            "losing_trades": 0,
            "total_pnl": 0.0,
            "start_time": None
        }
        
    def _get_strategy(self, config: BotConfig):
        """Factory method to initialize the correct strategy."""
        if config.strategy == "pairs_trading":
            return PairsTradingStrategy(
                z_score_threshold=config.z_score_entry,
                use_adaptive_threshold=config.use_adaptive_threshold
            )
        elif config.strategy == "momentum":
            from app.signal_generator.strategies.momentum import MomentumStrategy
            return MomentumStrategy(
                rsi_period=config.rsi_period,
                rsi_overbought=config.rsi_overbought,
                rsi_oversold=config.rsi_oversold,
                macd_fast=config.macd_fast,
                macd_slow=config.macd_slow,
                macd_signal=config.macd_signal
            )
        elif config.strategy == "mean_reversion":
            from app.signal_generator.strategies.mean_reversion import MeanReversionStrategy
            return MeanReversionStrategy(
                bb_period=config.bb_period,
                bb_std=config.bb_std
            )
        else:
            # Default to pairs trading if unknown
            logger.warning(f"Unknown strategy {config.strategy}, defaulting to pairs_trading")
            return PairsTradingStrategy(
                z_score_threshold=config.z_score_entry,
                use_adaptive_threshold=config.use_adaptive_threshold
            )
        
    async def start(self):
        """Start the trading bot."""
        if self.running:
            logger.warning("Bot is already running")
            return
        
        self.running = True
        self.stats["start_time"] = datetime.now()
        logger.info(f"🤖 Bot STARTED with strategy: {self.config.strategy}")
        
        # Start WebSocket for all symbols
        all_symbols = set()
        for symbol_a, symbol_b in self.config.pairs:
            all_symbols.add(symbol_a)
            if symbol_b: # symbol_b might be None or empty for single asset strategies if we change frontend later
                all_symbols.add(symbol_b)
        self.ws_manager.start(list(all_symbols))
        
        # Main monitoring loop
        try:
            while self.running:
                await self._monitor_and_trade()
                await asyncio.sleep(self.config.check_interval_seconds)
        except Exception as e:
            logger.error(f"Bot error: {e}")
        finally:
            self.running = False
            logger.info("🤖 Bot STOPPED")
    
    async def _monitor_and_trade(self):
        """Monitor assets and execute trades based on strategy."""
        if self.config.strategy == "pairs_trading":
            await self._monitor_pairs()
        else:
            await self._monitor_single_assets()

    async def _monitor_pairs(self):
        """Monitor pairs for Pairs Trading strategy."""
        for symbol_a, symbol_b in self.config.pairs:
            try:
                # Get historical data
                df_a = await self.market_data.get_historical_data(symbol_a, "1h", limit=200)
                df_b = await self.market_data.get_historical_data(symbol_b, "1h", limit=200)
                
                if df_a is None or df_b is None or df_a.empty or df_b.empty:
                    continue
                
                # Analyze pair
                analysis = self.strategy.analyze_pair(symbol_a, symbol_b, df_a['close'], df_b['close'])
                
                if analysis.get("status") == "error" or analysis.get("status") == "insufficient_data":
                    continue
                
                signal = analysis.get("signal")
                z_score = analysis.get("z_score")
                beta = analysis.get("beta")
                
                pair_key = f"{symbol_a}-{symbol_b}"
                has_position = pair_key in self.risk_manager.open_positions
                
                # Entry logic
                if not has_position and signal in ["LONG_SPREAD", "SHORT_SPREAD"]:
                    # Check entry filters
                    filters_ok = True
                    filter_reasons = []
                    
                    # Volume Filter
                    if self.config.require_volume_confirmation:
                        vol_ok, vol_msg = EntryFilterService.check_volume_confirmation(
                            df_a, self.config.min_volume_multiplier
                        )
                        if not vol_ok:
                            filters_ok = False
                            filter_reasons.append(vol_msg)
                            
                    # Trend Filter
                    if self.config.require_trend_alignment:
                        trend_ok, trend_msg = EntryFilterService.check_trend_alignment(
                            df_a, signal, self.config.trend_timeframe
                        )
                        if not trend_ok:
                            filters_ok = False
                            filter_reasons.append(trend_msg)
                            
                    # RSI Filter
                    if self.config.use_rsi_filter:
                        rsi_ok, rsi_msg = EntryFilterService.check_rsi_filter(
                            df_a, signal, self.config.min_rsi, self.config.max_rsi
                        )
                        if not rsi_ok:
                            filters_ok = False
                            filter_reasons.append(rsi_msg)

                    if filters_ok and abs(z_score) >= self.config.z_score_entry:
                        await self._execute_entry(symbol_a, symbol_b, signal, z_score, beta, df_a['close'].iloc[-1])
                    elif not filters_ok:
                        logger.info(f"Entry filtered for {pair_key}: {', '.join(filter_reasons)}")
                
                # Exit logic
                elif has_position:
                    position = self.risk_manager.open_positions[pair_key]
                    current_price = df_a['close'].iloc[-1]
                    
                    # Check Advanced Stop Loss (ATR/Chandelier)
                    # Note: We need to store stop price in position or calculate dynamically
                    # For now, using risk manager's dynamic calculation
                    # Ideally, stop price is set at entry and updated (trailing)
                    
                    # Check Trailing Stop
                    if self.config.stop_loss_method == "trailing":
                        # This would need state in position to track highest price
                        pass 

                    if self.risk_manager.check_stop_loss(symbol_a, symbol_b, z_score):
                        await self._execute_exit(symbol_a, symbol_b, "STOP_LOSS")
                    elif signal == "EXIT" or abs(z_score) <= self.config.z_score_exit:
                        await self._execute_exit(symbol_a, symbol_b, "SIGNAL")
                        
            except Exception as e:
                logger.error(f"Error monitoring {symbol_a}-{symbol_b}: {e}")

    async def _monitor_single_assets(self):
        """Monitor individual assets for Momentum/Mean Reversion strategies."""
        # Extract unique symbols from pairs list
        unique_symbols = set()
        for pair in self.config.pairs:
            unique_symbols.add(pair[0])
            if len(pair) > 1 and pair[1]:
                unique_symbols.add(pair[1])
        
        for symbol in unique_symbols:
            try:
                # Get historical data
                df = await self.market_data.get_historical_data(symbol, "1h", limit=200)
                
                if df is None or df.empty:
                    continue
                
                # Analyze asset
                analysis = self.strategy.analyze_pair(symbol, None, df['close'], None)
                
                if analysis.get("status") == "error" or analysis.get("status") == "insufficient_data":
                    continue
                
                signal = analysis.get("signal")
                confidence = analysis.get("confidence", 0)
                
                # Check filters
                if confidence < self.config.min_confidence:
                    continue

                # TODO: Implement single asset execution logic
                # For now, just log signals
                if signal in ["BUY", "SELL"]:
                    logger.info(f"SIGNAL: {signal} {symbol} ({self.config.strategy}) Conf: {confidence}%")
                    
            except Exception as e:
                logger.error(f"Error monitoring {symbol}: {e}")
    
    async def _execute_entry(self, symbol_a: str, symbol_b: str, signal: str, z_score: float, beta: float, price: float):
        """Execute entry trade."""
        if not self.config.enable_auto_trading:
            logger.info(f"Auto-trading disabled. Would enter {signal} for {symbol_a}-{symbol_b} at Z={z_score:.2f}")
            return
        
        # Calculate Position Size
        position_size = PositionSizer.get_position_size(
            method=self.config.position_sizing_method,
            capital=self.config.max_capital_per_pair,
            price=price,
            # Kwargs for specific methods
            win_rate=self.config.min_win_rate / 100.0,
            kelly_fraction=self.config.kelly_fraction,
            risk_per_trade_pct=self.config.risk_per_trade_pct,
            atr=0.0, # TODO: Pass ATR
            atr_multiplier=self.config.atr_multiplier
        )
        
        # Check risk limits
        can_open, reason = self.risk_manager.can_open_position(
            symbol_a, symbol_b, position_size
        )
        
        if not can_open:
            logger.warning(f"Cannot open position: {reason}")
            return
        
        # Execute trade
        result = self.executor.execute_pairs_trade(
            symbol_a=symbol_a,
            symbol_b=symbol_b,
            signal=signal,
            beta=beta,
            capital=position_size,
            slippage_tolerance=self.config.slippage_tolerance
        )
        
        if result["status"] == "success":
            # Register position with risk manager
            orders = result["orders"]
            self.risk_manager.open_position(
                symbol_a=symbol_a,
                symbol_b=symbol_b,
                entry_z_score=z_score,
                capital=position_size,
                quantity_a=orders["order_a"]["quantity"],
                quantity_b=orders["order_b"]["quantity"],
                signal=signal
            )
            
            logger.info(f"✅ ENTRY: {signal} {symbol_a}-{symbol_b} at Z={z_score:.2f} Size=${position_size:.2f}")
            self.stats["total_trades"] += 1
        else:
            logger.error(f"❌ Entry failed: {result.get('message')}")
    
    async def _execute_exit(self, symbol_a: str, symbol_b: str, reason: str):
        """Execute exit trade."""
        pair_key = f"{symbol_a}-{symbol_b}"
        position = self.risk_manager.open_positions.get(pair_key)
        
        if not position:
            return
        
        if not self.config.enable_auto_trading:
            logger.info(f"Auto-trading disabled. Would exit {symbol_a}-{symbol_b} ({reason})")
            return
        
        # Execute exit
        result = self.executor.close_pairs_position(
            symbol_a=symbol_a,
            symbol_b=symbol_b,
            quantity_a=position.quantity_a,
            quantity_b=position.quantity_b,
            original_signal=position.signal
        )
        
        if result["status"] == "success":
            # Calculate P&L (simplified - would need actual fill prices)
            pnl = 0.0  # TODO: Calculate actual P&L from order fills
            
            # Close position in risk manager
            self.risk_manager.close_position(symbol_a, symbol_b, pnl)
            
            # Update stats
            if pnl > 0:
                self.stats["winning_trades"] += 1
            else:
                self.stats["losing_trades"] += 1
            self.stats["total_pnl"] += pnl
            
            logger.info(f"✅ EXIT: {symbol_a}-{symbol_b} ({reason}) P&L: ${pnl:.2f}")
        else:
            logger.error(f"❌ Exit failed: {result.get('message')}")
    
    def stop(self):
        """Stop the trading bot."""
        self.running = False
        logger.info("Stopping bot...")
    
    def get_stats(self) -> Dict:
        """Get bot statistics."""
        win_rate = (
            self.stats["winning_trades"] / self.stats["total_trades"]
            if self.stats["total_trades"] > 0
            else 0
        )
        
        return {
            **self.stats,
            "win_rate": win_rate,
            "running": self.running,
            "risk_status": self.risk_manager.get_status()
        }


# Global bot instances
_active_bots: Dict[str, PairsTradingBot] = {}

def create_bot(bot_id: str, config: BotConfig) -> PairsTradingBot:
    """Create a new bot instance."""
    bot = PairsTradingBot(config)
    _active_bots[bot_id] = bot
    return bot

def get_bot(bot_id: str) -> Optional[PairsTradingBot]:
    """Get an active bot by ID."""
    return _active_bots.get(bot_id)

def stop_bot(bot_id: str):
    """Stop and remove a bot."""
    bot = _active_bots.get(bot_id)
    if bot:
        bot.stop()
        _active_bots.pop(bot_id)

def get_all_bots() -> Dict[str, PairsTradingBot]:
    """Get all active bots."""
    return _active_bots.copy()
