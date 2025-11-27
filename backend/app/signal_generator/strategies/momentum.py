import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from .base import BaseStrategy

class MomentumStrategy(BaseStrategy):
    """
    Momentum Trading Strategy
    
    Uses RSI and MACD to identify strong trends and potential reversals.
    """
    
    def __init__(self, 
                 rsi_period: int = 14, 
                 rsi_overbought: float = 70.0, 
                 rsi_oversold: float = 30.0,
                 macd_fast: int = 12,
                 macd_slow: int = 26,
                 macd_signal: int = 9):
        self.rsi_period = rsi_period
        self.rsi_overbought = rsi_overbought
        self.rsi_oversold = rsi_oversold
        self.macd_fast = macd_fast
        self.macd_slow = macd_slow
        self.macd_signal = macd_signal

    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))

    def calculate_macd(self, prices: pd.Series) -> pd.DataFrame:
        exp1 = prices.ewm(span=self.macd_fast, adjust=False).mean()
        exp2 = prices.ewm(span=self.macd_slow, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=self.macd_signal, adjust=False).mean()
        hist = macd - signal
        return pd.DataFrame({'macd': macd, 'signal': signal, 'hist': hist})

    def analyze_pair(self, symbol_a: str, symbol_b: str, data_a: pd.Series, data_b: pd.Series = None) -> Dict:
        """
        Analyze a single asset (symbol_a) for momentum signals.
        symbol_b and data_b are ignored for this strategy.
        """
        try:
            if len(data_a) < max(self.rsi_period, self.macd_slow) + 2:
                return {"status": "insufficient_data"}

            # Calculate Indicators
            rsi = self.calculate_rsi(data_a, self.rsi_period)
            macd_df = self.calculate_macd(data_a)
            
            current_rsi = rsi.iloc[-1]
            current_macd = macd_df['macd'].iloc[-1]
            current_signal = macd_df['signal'].iloc[-1]
            prev_macd = macd_df['macd'].iloc[-2]
            prev_signal = macd_df['signal'].iloc[-2]
            
            signal = "NEUTRAL"
            confidence = 0.0
            
            # Logic:
            # Buy: RSI < Oversold AND MACD crosses above Signal
            # Sell: RSI > Overbought AND MACD crosses below Signal
            
            macd_bullish_cross = prev_macd < prev_signal and current_macd > current_signal
            macd_bearish_cross = prev_macd > prev_signal and current_macd < current_signal
            
            if current_rsi < self.rsi_oversold and macd_bullish_cross:
                signal = "BUY"
                confidence = 80.0
            elif current_rsi > self.rsi_overbought and macd_bearish_cross:
                signal = "SELL"
                confidence = 80.0
            elif current_rsi < self.rsi_oversold:
                signal = "NEUTRAL" # Wait for confirmation
                confidence = 40.0
            elif current_rsi > self.rsi_overbought:
                signal = "NEUTRAL" # Wait for confirmation
                confidence = 40.0
                
            return {
                "pair": symbol_a,
                "signal": signal,
                "confidence": confidence,
                "metadata": {
                    "rsi": float(current_rsi),
                    "macd": float(current_macd),
                    "macd_signal": float(current_signal),
                    "price": float(data_a.iloc[-1])
                }
            }
            
        except Exception as e:
            return {"status": "error", "message": str(e)}
