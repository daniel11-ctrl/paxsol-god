"""
Entry Filters Module
Implements advanced entry conditions including volume, trend, and momentum filters.
"""
import logging
from typing import Dict, Optional, Tuple
import pandas as pd

logger = logging.getLogger(__name__)

class EntryFilterService:
    """
    Validates trade entries based on configured filters.
    """
    
    @staticmethod
    def check_volume_confirmation(
        df: pd.DataFrame,
        min_multiplier: float = 2.0
    ) -> Tuple[bool, str]:
        """
        Check if current volume is significantly higher than average.
        """
        if df is None or df.empty or 'volume' not in df.columns:
            return True, "No volume data"
            
        current_volume = df['volume'].iloc[-1]
        avg_volume = df['volume'].rolling(window=20).mean().iloc[-1]
        
        if avg_volume == 0:
            return True, "Average volume is zero"
            
        ratio = current_volume / avg_volume
        
        if ratio >= min_multiplier:
            return True, f"Volume spike {ratio:.1f}x avg"
        else:
            return False, f"Volume {ratio:.1f}x < {min_multiplier}x avg"

    @staticmethod
    def check_trend_alignment(
        df: pd.DataFrame,
        signal_type: str,
        timeframe: str = "4h" # Placeholder for now
    ) -> Tuple[bool, str]:
        """
        Check if trade aligns with higher timeframe trend.
        Note: Requires multi-timeframe data which we assume is passed in df for now
        or calculated via simple moving averages.
        """
        if df is None or df.empty or 'close' not in df.columns:
            return True, "No price data"
            
        # Simple trend check using 200 EMA
        ema200 = df['close'].ewm(span=200, adjust=False).mean().iloc[-1]
        current_price = df['close'].iloc[-1]
        
        is_uptrend = current_price > ema200
        
        if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
            if is_uptrend:
                return True, "Aligned with uptrend"
            else:
                return False, "Counter-trend (Price < 200 EMA)"
        else: # SELL/SHORT
            if not is_uptrend:
                return True, "Aligned with downtrend"
            else:
                return False, "Counter-trend (Price > 200 EMA)"

    @staticmethod
    def check_rsi_filter(
        df: pd.DataFrame,
        signal_type: str,
        min_rsi: int = 30,
        max_rsi: int = 70
    ) -> Tuple[bool, str]:
        """
        Check if RSI is within acceptable range.
        """
        if df is None or df.empty:
            return True, "No data"
            
        # Calculate RSI if not present
        if 'rsi' not in df.columns:
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            current_rsi = rsi.iloc[-1]
        else:
            current_rsi = df['rsi'].iloc[-1]
            
        if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
            # For buys, we might want to avoid overbought (RSI > 70)
            # or ensure we are not too oversold if looking for momentum
            if current_rsi < min_rsi:
                return False, f"RSI {current_rsi:.1f} < {min_rsi} (Oversold)"
            if current_rsi > max_rsi:
                return False, f"RSI {current_rsi:.1f} > {max_rsi} (Overbought)"
        else:
            # For sells
            if current_rsi > max_rsi:
                return False, f"RSI {current_rsi:.1f} > {max_rsi} (Overbought)"
            if current_rsi < min_rsi:
                return False, f"RSI {current_rsi:.1f} < {min_rsi} (Oversold)"
                
        return True, f"RSI {current_rsi:.1f} OK"

    @staticmethod
    def check_adx_filter(
        df: pd.DataFrame,
        min_adx: float = 25.0
    ) -> Tuple[bool, str]:
        """
        Check if trend strength is sufficient.
        """
        # Placeholder for ADX calculation
        # Assuming ADX is pre-calculated or we skip for now
        if 'adx' in df.columns:
            current_adx = df['adx'].iloc[-1]
            if current_adx >= min_adx:
                return True, f"ADX {current_adx:.1f} >= {min_adx}"
            else:
                return False, f"ADX {current_adx:.1f} < {min_adx} (Weak Trend)"
        
        return True, "ADX data missing"
