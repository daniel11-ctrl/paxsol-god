import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from .base import BaseStrategy

class MeanReversionStrategy(BaseStrategy):
    """
    Mean Reversion Strategy
    
    Uses Bollinger Bands to identify overbought/oversold conditions.
    """
    
    def __init__(self, 
                 bb_period: int = 20, 
                 bb_std: float = 2.0):
        self.bb_period = bb_period
        self.bb_std = bb_std

    def calculate_bollinger_bands(self, prices: pd.Series) -> pd.DataFrame:
        sma = prices.rolling(window=self.bb_period).mean()
        std = prices.rolling(window=self.bb_period).std()
        upper = sma + (std * self.bb_std)
        lower = sma - (std * self.bb_std)
        return pd.DataFrame({'sma': sma, 'upper': upper, 'lower': lower})

    def analyze_pair(self, symbol_a: str, symbol_b: str, data_a: pd.Series, data_b: pd.Series = None) -> Dict:
        """
        Analyze a single asset (symbol_a) for mean reversion signals.
        symbol_b and data_b are ignored for this strategy.
        """
        try:
            if len(data_a) < self.bb_period + 1:
                return {"status": "insufficient_data"}

            # Calculate Indicators
            bb = self.calculate_bollinger_bands(data_a)
            
            current_price = data_a.iloc[-1]
            upper = bb['upper'].iloc[-1]
            lower = bb['lower'].iloc[-1]
            sma = bb['sma'].iloc[-1]
            
            signal = "NEUTRAL"
            confidence = 0.0
            
            # Logic:
            # Buy: Price < Lower Band
            # Sell: Price > Upper Band
            # Exit: Price crosses SMA (optional, but good for mean reversion)
            
            if current_price < lower:
                signal = "BUY"
                confidence = 85.0
            elif current_price > upper:
                signal = "SELL"
                confidence = 85.0
            elif abs(current_price - sma) < (upper - lower) * 0.1:
                signal = "EXIT" # Close to mean
                confidence = 50.0
                
            return {
                "pair": symbol_a,
                "signal": signal,
                "confidence": confidence,
                "metadata": {
                    "price": float(current_price),
                    "upper_band": float(upper),
                    "lower_band": float(lower),
                    "sma": float(sma)
                }
            }
            
        except Exception as e:
            return {"status": "error", "message": str(e)}
