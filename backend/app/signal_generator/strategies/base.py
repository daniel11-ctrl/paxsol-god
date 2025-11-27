from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import pandas as pd

class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies.
    """
    
    @abstractmethod
    def analyze_pair(self, symbol_a: str, symbol_b: str, data_a: pd.Series, data_b: pd.Series) -> Dict:
        """
        Analyze a pair of assets (or single asset if symbol_b is None) and return signal.
        
        Returns:
            Dict containing:
            - signal: "BUY", "SELL", "EXIT", "NEUTRAL", "LONG_SPREAD", "SHORT_SPREAD"
            - confidence: float (0-100)
            - metadata: Dict with strategy-specific metrics (e.g., z_score, rsi)
        """
        pass
