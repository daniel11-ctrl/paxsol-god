import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from statsmodels.tsa.stattools import adfuller
from datetime import datetime
import logging
import numpy as np

logger = logging.getLogger(__name__)

def _scan_pairs_worker(df, threshold):
    """
    Worker function for process pool execution.
    Must be top-level to be picklable.
    """
    n = df.shape[1]
    keys = df.keys()
    pairs = []
    
    # Re-configure logger for worker process if needed, or just print
    # print(f"Starting pairs scan for {n} assets (Process)")
    
    for i in range(n):
        for j in range(i + 1, n):
            try:
                s1 = df[keys[i]]
                s2 = df[keys[j]]
                
                log_s1 = np.log(s1)
                log_s2 = np.log(s2)
                
                cov = np.cov(log_s1, log_s2)[0, 1]
                var = np.var(log_s2)
                beta = cov / var
                
                spread = log_s1 - beta * log_s2
                
                # ADF Test
                # Use maxlag=1 to speed up test for MVP
                adf_result = adfuller(spread, maxlag=1)
                p_value = adf_result[1]
                
                if p_value < threshold:
                    pairs.append((keys[i], keys[j], p_value, beta))
                    
            except Exception as e:
                continue
    return pairs

from .base import BaseStrategy

class PairsTradingStrategy(BaseStrategy):
    """
    Statistical Arbitrage Strategy (Pairs Trading)
    
    Logic:
    1. Identify pairs of assets that are cointegrated (move together long-term).
    2. Model the spread between them as a mean-reverting process (Ornstein-Uhlenbeck).
    3. Generate signals when the spread deviates significantly from the mean (Z-Score).
    """
    
    def __init__(self, lookback_period: int = 200, z_score_threshold: float = 2.0, use_adaptive_threshold: bool = True):
        self.lookback_period = lookback_period
        self.z_score_threshold = z_score_threshold
        self.use_adaptive_threshold = use_adaptive_threshold
        self.cointegrated_pairs = []
        
    def find_cointegrated_pairs(self, prices: pd.DataFrame, p_value_threshold: float = 0.05) -> List[Tuple[str, str, float]]:
        """
        Scan for cointegrated pairs using Augmented Dickey-Fuller test on the spread.
        Synchronous version for stability.
        """
        n = prices.shape[1]
        keys = prices.keys()
        pairs = []
        
        logger.info(f"Starting pairs scan for {n} assets (Sync)")
        
        # Limit to first few pairs for debugging/stability
        limit_checks = 5
        checks = 0
        
        for i in range(n):
            for j in range(i + 1, n):
                if checks >= limit_checks:
                    break
                checks += 1
                
                try:
                    logger.info(f"Checking pair {keys[i]}-{keys[j]}")
                    s1 = prices[keys[i]]
                    s2 = prices[keys[j]]
                    
                    log_s1 = np.log(s1)
                    log_s2 = np.log(s2)
                    
                    cov = np.cov(log_s1, log_s2)[0, 1]
                    var = np.var(log_s2)
                    beta = cov / var
                    
                    spread = log_s1 - beta * log_s2
                    
                    # ADF Test - Use maxlag=1 to speed up test for MVP
                    adf_result = adfuller(spread, maxlag=1)
                    p_value = adf_result[1]
                    logger.info(f"ADF result for {keys[i]}-{keys[j]}: p={p_value}")
                    
                    # Validate beta is a valid number (not NaN or Inf)
                    if not np.isfinite(beta):
                        logger.warning(f"Skipping pair {keys[i]}-{keys[j]} due to invalid beta: {beta}")
                        continue
                    
                    if p_value < p_value_threshold:
                        pairs.append((keys[i], keys[j], p_value, beta))
                        logger.info(f"Found cointegrated pair: {keys[i]}-{keys[j]} (p={p_value:.4f})")
                        
                except Exception as e:
                    logger.warning(f"Error checking pair {keys[i]}-{keys[j]}: {e}")
                    continue
            if checks >= limit_checks:
                break
                
        logger.info("Pairs scan completed")
        self.cointegrated_pairs = pairs
        return pairs

    def calculate_z_score(self, series: pd.Series, window: int) -> pd.Series:
        """Calculate rolling Z-Score."""
        mean = series.rolling(window=window).mean()
        std = series.rolling(window=window).std()
        return (series - mean) / std
    
    def calculate_adaptive_threshold(self, spread: pd.Series, base_threshold: float = 2.0) -> float:
        """
        Calculate adaptive Z-score threshold based on spread volatility.
        Higher volatility = higher threshold to reduce false signals.
        """
        try:
            current_vol = spread.rolling(window=20).std().iloc[-1]
            avg_vol = spread.rolling(window=200).std().mean()
            
            if pd.isna(current_vol) or pd.isna(avg_vol) or avg_vol == 0:
                return base_threshold
            
            # Increase threshold during high volatility
            vol_ratio = current_vol / avg_vol
            if vol_ratio > 1.5:
                return base_threshold * 1.5
            elif vol_ratio > 1.2:
                return base_threshold * 1.2
            return base_threshold
        except Exception as e:
            logger.warning(f"Error calculating adaptive threshold: {e}")
            return base_threshold
    
    def check_volatility_filter(self, spread: pd.Series) -> bool:
        """
        Check if current volatility is within acceptable range for trading.
        Returns True if volatility is normal, False if too extreme.
        """
        try:
            current_vol = spread.rolling(window=20).std().iloc[-1]
            avg_vol = spread.rolling(window=200).std().mean()
            
            if pd.isna(current_vol) or pd.isna(avg_vol):
                return False
            
            # Skip trading if volatility is too high (> 2x average)
            return current_vol < avg_vol * 2.0
        except Exception as e:
            logger.warning(f"Error in volatility filter: {e}")
            return True  # Default to allowing trade
    
    def check_trend_filter(self, spread: pd.Series, window: int = 50) -> bool:
        """
        Check if spread is mean-reverting (no strong trend).
        Returns True if suitable for mean reversion trading.
        """
        try:
            # Calculate moving average
            ma = spread.rolling(window=window).mean()
            current_ma = ma.iloc[-1]
            prev_ma = ma.iloc[-window]
            
            if pd.isna(current_ma) or pd.isna(prev_ma):
                return True
            
            # Check if MA is relatively flat (< 10% change)
            ma_change = abs((current_ma - prev_ma) / prev_ma) if prev_ma != 0 else 0
            return ma_change < 0.1
        except Exception as e:
            logger.warning(f"Error in trend filter: {e}")
            return True  # Default to allowing trade

    def analyze_pair(self, symbol_a: str, symbol_b: str, data_a: pd.Series, data_b: pd.Series) -> Dict:
        """
        Analyze a specific pair for trading signals.
        """
        try:
            # Ensure alignment
            df = pd.DataFrame({symbol_a: data_a, symbol_b: data_b}).dropna()
            
            if len(df) < self.lookback_period:
                return {"status": "insufficient_data"}
            
            log_a = np.log(df[symbol_a])
            log_b = np.log(df[symbol_b])
            
            # Calculate dynamic hedge ratio (rolling beta)
            # For MVP, we can use a rolling window OLS or simple ratio
            # Using rolling window for more responsiveness
            window = 50
            rolling_cov = log_a.rolling(window=window).cov(log_b)
            rolling_var = log_b.rolling(window=window).var()
            beta = rolling_cov / rolling_var
            
            # Spread
            spread = log_a - beta * log_b
            
            # Apply filters
            volatility_ok = self.check_volatility_filter(spread)
            trend_ok = self.check_trend_filter(spread)
            
            if not volatility_ok:
                logger.info(f"Volatility filter triggered for {symbol_a}-{symbol_b}")
            if not trend_ok:
                logger.info(f"Trend filter triggered for {symbol_a}-{symbol_b}")
            
            # Z-Score
            z_score = self.calculate_z_score(spread, window=self.lookback_period)
            
            current_z = z_score.iloc[-1]
            current_beta = beta.iloc[-1]
            
            # Calculate adaptive threshold if enabled
            if self.use_adaptive_threshold:
                threshold = self.calculate_adaptive_threshold(spread, self.z_score_threshold)
            else:
                threshold = self.z_score_threshold
            
            signal = "NEUTRAL"
            
            # Only generate signals if filters pass
            if volatility_ok and trend_ok:
                if current_z > threshold:
                    signal = "SHORT_SPREAD"  # Short A, Long B
                elif current_z < -threshold:
                    signal = "LONG_SPREAD"  # Long A, Short B
                elif abs(current_z) < 0.5:
                    signal = "EXIT"  # Reverted to mean
            else:
                signal = "NEUTRAL"  # Filters failed, no trade
                
            return {
                "pair": f"{symbol_a}-{symbol_b}",
                "signal": signal,
                "z_score": float(current_z),
                "beta": float(current_beta),
                "spread_value": float(spread.iloc[-1]),
                "price_a": float(df[symbol_a].iloc[-1]),
                "price_b": float(df[symbol_b].iloc[-1]),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing pair {symbol_a}-{symbol_b}: {e}")
            return {"status": "error", "message": str(e)}
