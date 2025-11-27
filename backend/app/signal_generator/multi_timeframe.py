from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np
from app.signal_generator.data_collectors.price_collector import PriceCollector


class MultiTimeframeAnalyzer:
    """
    Analyzes multiple timeframes to determine overall trend and key levels.
    
    This helps filter trades by ensuring alignment with higher timeframe trends
    and identifying important support/resistance levels.
    """
    
    def __init__(self, price_collector: PriceCollector):
        self.price_collector = price_collector
    
    def analyze_trend_alignment(self, symbol: str) -> Dict:
        """
        Analyze trend across multiple timeframes.
        
        Returns:
            {
                'trend_4h': 'bullish'|'bearish'|'neutral',
                'trend_1d': 'bullish'|'bearish'|'neutral',
                'alignment': 'aligned'|'conflicted'|'neutral',
                'confidence_multiplier': float (1.0 to 1.2)
            }
        """
        try:
            # Get higher timeframe data
            df_4h = self.price_collector.get_klines(symbol, interval="4h", limit=50)
            df_1d = self.price_collector.get_klines(symbol, interval="1d", limit=30)
            
            if df_4h.empty or df_1d.empty:
                return self._neutral_result()
            
            # Calculate trend for each timeframe
            trend_4h = self._calculate_trend(df_4h)
            trend_1d = self._calculate_trend(df_1d)
            
            # Determine alignment
            if trend_4h == trend_1d and trend_4h != 'neutral':
                alignment = 'aligned'
                confidence_multiplier = 1.15  # 15% boost for aligned trends
            elif trend_4h == 'neutral' or trend_1d == 'neutral':
                alignment = 'neutral'
                confidence_multiplier = 1.0
            else:
                alignment = 'conflicted'
                confidence_multiplier = 0.9  # 10% penalty for conflicting trends
            
            return {
                'trend_4h': trend_4h,
                'trend_1d': trend_1d,
                'alignment': alignment,
                'confidence_multiplier': confidence_multiplier,
                'reasoning': self._format_trend_reasoning(trend_4h, trend_1d, alignment)
            }
        
        except Exception as e:
            return self._neutral_result()
    
    def find_key_levels(self, symbol: str) -> Dict[str, List[float]]:
        """
        Identify key support and resistance levels from daily chart.
        
        Returns:
            {
                'support_levels': [price1, price2, ...],
                'resistance_levels': [price1, price2, ...]
            }
        """
        try:
            df_1d = self.price_collector.get_klines(symbol, interval="1d", limit=90)
            
            if df_1d.empty or len(df_1d) < 20:
                return {'support_levels': [], 'resistance_levels': []}
            
            # Find swing highs and lows
            swing_highs = self._find_swing_points(df_1d['high'], window=5, point_type='high')
            swing_lows = self._find_swing_points(df_1d['low'], window=5, point_type='low')
            
            # Cluster nearby levels
            resistance_levels = self._cluster_levels(swing_highs, tolerance=0.02)
            support_levels = self._cluster_levels(swing_lows, tolerance=0.02)
            
            # Sort and return top 5 of each
            resistance_levels = sorted(resistance_levels, reverse=True)[:5]
            support_levels = sorted(support_levels)[:5]
            
            return {
                'support_levels': support_levels,
                'resistance_levels': resistance_levels
            }
        
        except Exception:
            return {'support_levels': [], 'resistance_levels': []}
    
    def check_level_proximity(self, current_price: float, levels: Dict[str, List[float]], 
                              threshold: float = 0.01) -> Optional[Dict]:
        """
        Check if current price is near a key level.
        
        Args:
            current_price: Current market price
            levels: Dict with 'support_levels' and 'resistance_levels'
            threshold: Distance threshold (1% default)
        
        Returns:
            {
                'near_level': True|False,
                'level_type': 'support'|'resistance'|None,
                'level_price': float|None,
                'distance_pct': float|None
            }
        """
        support_levels = levels.get('support_levels', [])
        resistance_levels = levels.get('resistance_levels', [])
        
        # Check resistance levels
        for level in resistance_levels:
            distance_pct = abs(current_price - level) / level
            if distance_pct <= threshold:
                return {
                    'near_level': True,
                    'level_type': 'resistance',
                    'level_price': level,
                    'distance_pct': distance_pct
                }
        
        # Check support levels
        for level in support_levels:
            distance_pct = abs(current_price - level) / level
            if distance_pct <= threshold:
                return {
                    'near_level': True,
                    'level_type': 'support',
                    'level_price': level,
                    'distance_pct': distance_pct
                }
        
        return {
            'near_level': False,
            'level_type': None,
            'level_price': None,
            'distance_pct': None
        }
    
    def _calculate_trend(self, df: pd.DataFrame, lookback: int = 20) -> str:
        """
        Calculate trend direction using multiple methods.
        
        Returns:
            'bullish', 'bearish', or 'neutral'
        """
        if len(df) < lookback:
            return 'neutral'
        
        # Method 1: Moving average slope
        ma = df['close'].rolling(lookback).mean()
        if len(ma) < 2:
            return 'neutral'
        
        ma_slope = (ma.iloc[-1] - ma.iloc[-lookback]) / ma.iloc[-lookback]
        
        # Method 2: Price position relative to MA
        current_price = df['close'].iloc[-1]
        current_ma = ma.iloc[-1]
        
        if pd.isna(current_ma) or current_ma == 0:
            return 'neutral'
        
        price_vs_ma = (current_price - current_ma) / current_ma
        
        # Method 3: Higher highs / Lower lows
        recent_highs = df['high'].tail(lookback)
        recent_lows = df['low'].tail(lookback)
        
        higher_highs = recent_highs.iloc[-1] > recent_highs.iloc[0]
        higher_lows = recent_lows.iloc[-1] > recent_lows.iloc[0]
        lower_highs = recent_highs.iloc[-1] < recent_highs.iloc[0]
        lower_lows = recent_lows.iloc[-1] < recent_lows.iloc[0]
        
        # Combine signals
        bullish_signals = 0
        bearish_signals = 0
        
        if ma_slope > 0.02:  # 2% upward slope
            bullish_signals += 1
        elif ma_slope < -0.02:
            bearish_signals += 1
        
        if price_vs_ma > 0.01:  # Price 1% above MA
            bullish_signals += 1
        elif price_vs_ma < -0.01:
            bearish_signals += 1
        
        if higher_highs and higher_lows:
            bullish_signals += 1
        elif lower_highs and lower_lows:
            bearish_signals += 1
        
        # Determine trend
        if bullish_signals >= 2:
            return 'bullish'
        elif bearish_signals >= 2:
            return 'bearish'
        else:
            return 'neutral'
    
    def _find_swing_points(self, series: pd.Series, window: int = 5, 
                          point_type: str = 'high') -> List[float]:
        """
        Find swing highs or lows in a price series.
        
        Args:
            series: Price series (high or low)
            window: Window size for swing detection
            point_type: 'high' or 'low'
        
        Returns:
            List of swing point prices
        """
        swing_points = []
        
        for i in range(window, len(series) - window):
            window_slice = series.iloc[i-window:i+window+1]
            
            if point_type == 'high':
                if series.iloc[i] == window_slice.max():
                    swing_points.append(float(series.iloc[i]))
            else:  # low
                if series.iloc[i] == window_slice.min():
                    swing_points.append(float(series.iloc[i]))
        
        return swing_points
    
    def _cluster_levels(self, levels: List[float], tolerance: float = 0.02) -> List[float]:
        """
        Cluster nearby price levels together.
        
        Args:
            levels: List of price levels
            tolerance: Distance tolerance (2% default)
        
        Returns:
            List of clustered levels (averages)
        """
        if not levels:
            return []
        
        levels = sorted(levels)
        clusters = []
        current_cluster = [levels[0]]
        
        for level in levels[1:]:
            # Check if level is within tolerance of cluster average
            cluster_avg = sum(current_cluster) / len(current_cluster)
            distance = abs(level - cluster_avg) / cluster_avg
            
            if distance <= tolerance:
                current_cluster.append(level)
            else:
                # Finalize current cluster
                clusters.append(sum(current_cluster) / len(current_cluster))
                current_cluster = [level]
        
        # Add last cluster
        if current_cluster:
            clusters.append(sum(current_cluster) / len(current_cluster))
        
        return clusters
    
    def _format_trend_reasoning(self, trend_4h: str, trend_1d: str, alignment: str) -> str:
        """Format trend analysis into human-readable reasoning."""
        if alignment == 'aligned':
            return f"Higher timeframes aligned: 4H {trend_4h}, 1D {trend_1d}"
        elif alignment == 'conflicted':
            return f"Conflicting trends: 4H {trend_4h}, 1D {trend_1d}"
        else:
            return f"Neutral trends: 4H {trend_4h}, 1D {trend_1d}"
    
    def _neutral_result(self) -> Dict:
        """Return neutral result when analysis fails."""
        return {
            'trend_4h': 'neutral',
            'trend_1d': 'neutral',
            'alignment': 'neutral',
            'confidence_multiplier': 1.0,
            'reasoning': 'Insufficient data for multi-timeframe analysis'
        }
