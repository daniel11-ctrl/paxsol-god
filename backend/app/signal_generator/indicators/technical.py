import pandas as pd
import numpy as np
from typing import Dict


class TechnicalIndicators:
    """Calculate technical indicators manually"""
    
    @staticmethod
    def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_ema(df: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return df['close'].ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_sma(df: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Simple Moving Average"""
        return df['close'].rolling(window=period).mean()
    
    @staticmethod
    def calculate_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        ema_fast = TechnicalIndicators.calculate_ema(df, fast)
        ema_slow = TechnicalIndicators.calculate_ema(df, slow)
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd': float(macd_line.iloc[-1]) if not macd_line.empty else None,
            'signal': float(signal_line.iloc[-1]) if not signal_line.empty else None,
            'histogram': float(histogram.iloc[-1]) if not histogram.empty else None
        }
    
    @staticmethod
    def calculate_bollinger_bands(df: pd.DataFrame, period: int = 20, std: float = 2) -> Dict:
        """Calculate Bollinger Bands"""
        sma = TechnicalIndicators.calculate_sma(df, period)
        std_dev = df['close'].rolling(window=period).std()
        
        upper = sma + (std_dev * std)
        lower = sma - (std_dev * std)
        
        return {
            'upper': float(upper.iloc[-1]) if not upper.empty else None,
            'middle': float(sma.iloc[-1]) if not sma.empty else None,
            'lower': float(lower.iloc[-1]) if not lower.empty else None
        }
    
    @staticmethod
    def calculate_all(df: pd.DataFrame) -> Dict:
        """Calculate all indicators"""
        indicators = {}
        
        # RSI
        rsi = TechnicalIndicators.calculate_rsi(df)
        indicators['rsi'] = float(rsi.iloc[-1]) if not rsi.empty and not pd.isna(rsi.iloc[-1]) else None
        
        # MACD
        indicators['macd'] = TechnicalIndicators.calculate_macd(df)
        
        # Bollinger Bands
        indicators['bollinger'] = TechnicalIndicators.calculate_bollinger_bands(df)
        
        # Moving Averages
        sma_20 = TechnicalIndicators.calculate_sma(df, period=20)
        sma_50 = TechnicalIndicators.calculate_sma(df, period=50)
        ema_20 = TechnicalIndicators.calculate_ema(df, period=20)
        ema_50 = TechnicalIndicators.calculate_ema(df, period=50)
        
        indicators['sma_20'] = float(sma_20.iloc[-1]) if not sma_20.empty and not pd.isna(sma_20.iloc[-1]) else None
        indicators['sma_50'] = float(sma_50.iloc[-1]) if not sma_50.empty and not pd.isna(sma_50.iloc[-1]) else None
        indicators['ema_20'] = float(ema_20.iloc[-1]) if not ema_20.empty and not pd.isna(ema_20.iloc[-1]) else None
        indicators['ema_50'] = float(ema_50.iloc[-1]) if not ema_50.empty and not pd.isna(ema_50.iloc[-1]) else None
        
        # Current price
        indicators['current_price'] = float(df['close'].iloc[-1])
        
        return indicators
