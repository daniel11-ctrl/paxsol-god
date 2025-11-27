from typing import Dict, Optional, Tuple
import pandas as pd
import numpy as np


class EnhancedStrategies:
    """
    Enhanced trading strategies with multi-confirmation logic.
    
    These strategies improve upon basic indicator signals by requiring
    multiple confirmations before generating a signal, reducing false positives.
    """
    
    def __init__(self):
        self.min_confirmations = 3  # Require at least 3 confirmations
    
    def enhanced_momentum(self, indicators: Dict, df: pd.DataFrame) -> Optional[Tuple[str, float, str]]:
        """
        Enhanced momentum strategy with multiple confirmations.
        
        Confirmations:
        1. Price position relative to moving averages
        2. MACD alignment
        3. Volume confirmation
        4. RSI not in extreme zones
        
        Returns:
            (signal_type, confidence, reasoning) or None
        """
        confirmations = []
        current_price = indicators.get('current_price')
        sma_20 = indicators.get('sma_20')
        sma_50 = indicators.get('sma_50')
        macd_data = indicators.get('macd', {})
        rsi = indicators.get('rsi')
        
        if not all([current_price, sma_20, sma_50]):
            return None
        
        # Determine direction
        is_bullish = current_price > sma_20 > sma_50
        is_bearish = current_price < sma_20 < sma_50
        
        if not (is_bullish or is_bearish):
            return None
        
        signal_type = 'BUY' if is_bullish else 'SELL'
        
        # Confirmation 1: MA alignment
        confirmations.append("MA alignment")
        
        # Confirmation 2: MACD
        macd = macd_data.get('macd')
        signal_line = macd_data.get('signal')
        histogram = macd_data.get('histogram')
        
        if macd and signal_line and histogram:
            if (is_bullish and macd > signal_line and histogram > 0) or \
               (is_bearish and macd < signal_line and histogram < 0):
                confirmations.append("MACD aligned")
        
        # Confirmation 3: Volume
        if len(df) >= 20:
            current_volume = df['volume'].iloc[-1]
            avg_volume = df['volume'].rolling(20).mean().iloc[-1]
            
            if current_volume > avg_volume * 1.2:
                confirmations.append("volume spike")
        
        # Confirmation 4: RSI not extreme
        if rsi:
            if (is_bullish and 40 < rsi < 70) or (is_bearish and 30 < rsi < 60):
                confirmations.append("RSI healthy")
        
        # Require minimum confirmations
        if len(confirmations) < self.min_confirmations:
            return None
        
        # Calculate confidence based on confirmations
        base_confidence = 0.60
        bonus = (len(confirmations) - self.min_confirmations) * 0.05
        confidence = min(0.75, base_confidence + bonus)
        
        reasoning = f"Enhanced momentum: {', '.join(confirmations)} ({len(confirmations)}/4)"
        return (signal_type, confidence, reasoning)
    
    def enhanced_mean_reversion(self, indicators: Dict, df: pd.DataFrame) -> Optional[Tuple[str, float, str]]:
        """
        Context-aware mean reversion with dynamic thresholds.
        
        Adjusts RSI thresholds based on volatility and adds Bollinger Band confirmation.
        
        Returns:
            (signal_type, confidence, reasoning) or None
        """
        rsi = indicators.get('rsi')
        current_price = indicators.get('current_price')
        bb = indicators.get('bollinger', {})
        
        if not all([rsi, current_price, bb]):
            return None
        
        bb_upper = bb.get('upper')
        bb_lower = bb.get('lower')
        
        if not all([bb_upper, bb_lower]):
            return None
        
        # Calculate volatility
        if len(df) >= 24:
            volatility = df['close'].pct_change().rolling(24).std().iloc[-1]
        else:
            volatility = 0.02  # Default
        
        # Dynamic thresholds based on volatility
        if volatility > 0.03:  # High volatility
            oversold, overbought = 25, 75
            vol_label = "high volatility"
        elif volatility > 0.02:  # Medium volatility
            oversold, overbought = 28, 72
            vol_label = "medium volatility"
        else:  # Low volatility
            oversold, overbought = 30, 70
            vol_label = "low volatility"
        
        # Calculate Bollinger Band position (0 = lower band, 1 = upper band)
        bb_range = bb_upper - bb_lower
        if bb_range > 0:
            bb_position = (current_price - bb_lower) / bb_range
        else:
            return None
        
        # Check for oversold with BB confirmation
        if rsi < oversold and bb_position < 0.25:
            # Calculate confidence based on how oversold
            strength = (oversold - rsi) / oversold  # 0 to 1
            confidence = min(0.70, 0.55 + strength * 0.15)
            
            reasoning = f"Mean reversion: RSI {rsi:.1f} oversold + BB support ({vol_label})"
            return ('BUY', confidence, reasoning)
        
        # Check for overbought with BB confirmation
        if rsi > overbought and bb_position > 0.75:
            strength = (rsi - overbought) / (100 - overbought)
            confidence = min(0.70, 0.55 + strength * 0.15)
            
            reasoning = f"Mean reversion: RSI {rsi:.1f} overbought + BB resistance ({vol_label})"
            return ('SELL', confidence, reasoning)
        
        return None
    
    def enhanced_breakout(self, indicators: Dict, df: pd.DataFrame) -> Optional[Tuple[str, float, str]]:
        """
        Volume-confirmed breakout strategy.
        
        Requires both Bollinger Band breakout and volume spike for confirmation.
        
        Returns:
            (signal_type, confidence, reasoning) or None
        """
        current_price = indicators.get('current_price')
        bb = indicators.get('bollinger', {})
        
        if not current_price or not bb:
            return None
        
        bb_upper = bb.get('upper')
        bb_lower = bb.get('lower')
        
        if not all([bb_upper, bb_lower]):
            return None
        
        # Need sufficient data for volume analysis
        if len(df) < 20:
            return None
        
        current_volume = df['volume'].iloc[-1]
        avg_volume = df['volume'].rolling(20).mean().iloc[-1]
        
        # Require significant volume spike
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 0
        
        if volume_ratio < 1.5:  # Need at least 50% above average
            return None
        
        # Check for breakout above upper band
        if current_price > bb_upper:
            # Check momentum continuation (last 3 candles)
            if len(df) >= 3:
                recent_returns = df['close'].pct_change().tail(3).sum()
                if recent_returns > 0:
                    # Stronger volume = higher confidence
                    volume_strength = min(1.0, (volume_ratio - 1.5) / 1.5)  # 0 to 1
                    confidence = min(0.70, 0.60 + volume_strength * 0.10)
                    
                    reasoning = f"Breakout: price above BB upper + {volume_ratio:.1f}x volume"
                    return ('BUY', confidence, reasoning)
        
        # Check for breakdown below lower band
        if current_price < bb_lower:
            if len(df) >= 3:
                recent_returns = df['close'].pct_change().tail(3).sum()
                if recent_returns < 0:
                    volume_strength = min(1.0, (volume_ratio - 1.5) / 1.5)
                    confidence = min(0.70, 0.60 + volume_strength * 0.10)
                    
                    reasoning = f"Breakdown: price below BB lower + {volume_ratio:.1f}x volume"
                    return ('SELL', confidence, reasoning)
        
        return None
    
    def enhanced_ema_cross(self, indicators: Dict, df: pd.DataFrame) -> Optional[Tuple[str, float, str]]:
        """
        EMA crossover with trend strength confirmation.
        
        Only triggers when EMA cross is accompanied by strong trend.
        
        Returns:
            (signal_type, confidence, reasoning) or None
        """
        ema_20 = indicators.get('ema_20')
        ema_50 = indicators.get('ema_50')
        
        if not all([ema_20, ema_50]):
            return None
        
        # Need historical data to detect crossover
        if len(df) < 2:
            return None
        
        # Calculate EMAs for previous candle
        prev_close = df['close'].iloc[-2]
        prev_ema_20 = df['close'].ewm(span=20).mean().iloc[-2]
        prev_ema_50 = df['close'].ewm(span=50).mean().iloc[-2]
        
        # Detect crossover (current vs previous)
        bullish_cross = (ema_20 > ema_50) and (prev_ema_20 <= prev_ema_50)
        bearish_cross = (ema_20 < ema_50) and (prev_ema_20 >= prev_ema_50)
        
        if not (bullish_cross or bearish_cross):
            return None
        
        # Require trend strength confirmation
        if len(df) >= 50:
            # Calculate trend strength (linear regression slope)
            lookback = 50
            prices = df['close'].tail(lookback).values
            x = np.arange(lookback)
            
            try:
                slope, _ = np.polyfit(x, prices, 1)
                mean_price = prices.mean()
                trend_strength = abs(slope / mean_price) if mean_price > 0 else 0
            except:
                trend_strength = 0
            
            # Require minimum trend strength
            if trend_strength < 0.0001:  # Very weak trend
                return None
            
            # Calculate confidence based on trend strength
            strength_factor = min(1.0, trend_strength / 0.001)  # Normalize
            confidence = min(0.68, 0.58 + strength_factor * 0.10)
            
            signal_type = 'BUY' if bullish_cross else 'SELL'
            cross_type = "bullish" if bullish_cross else "bearish"
            
            reasoning = f"EMA cross: {cross_type} crossover + trend strength {trend_strength:.4f}"
            return (signal_type, confidence, reasoning)
        
        return None
