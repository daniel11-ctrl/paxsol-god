"""
Advanced Position Sizing Module
Implements Kelly Criterion, ATR-based sizing, and Risk Parity.
"""
import numpy as np
import pandas as pd
from typing import Dict, Optional

class PositionSizer:
    """
    Calculates optimal position sizes based on various strategies.
    """
    
    @staticmethod
    def calculate_kelly_size(
        win_rate: float,
        win_loss_ratio: float,
        bankroll: float,
        fraction: float = 0.25
    ) -> float:
        """
        Calculate position size using Kelly Criterion.
        
        Formula: f* = (bp - q) / b
        where:
        f* is the fraction of the current bankroll to wager
        b is the net odds received on the wager (win_loss_ratio)
        p is the probability of winning
        q is the probability of losing (1 - p)
        """
        if win_loss_ratio <= 0:
            return 0.0
            
        kelly_pct = (win_loss_ratio * win_rate - (1 - win_rate)) / win_loss_ratio
        
        # Apply fractional Kelly for safety (usually 0.25 or 0.5)
        safe_kelly = max(0.0, kelly_pct * fraction)
        
        # Cap at reasonable max (e.g., 20% of bankroll)
        capped_kelly = min(0.20, safe_kelly)
        
        return bankroll * capped_kelly

    @staticmethod
    def calculate_atr_size(
        capital: float,
        risk_per_trade_pct: float,
        entry_price: float,
        atr: float,
        atr_multiplier: float = 2.0
    ) -> float:
        """
        Calculate position size based on volatility (ATR).
        
        Risk Amount = Capital * Risk%
        Stop Distance = ATR * Multiplier
        Position Size = Risk Amount / Stop Distance
        """
        if atr <= 0 or entry_price <= 0:
            return 0.0
            
        risk_amount = capital * risk_per_trade_pct
        stop_distance = atr * atr_multiplier
        
        # Position size in units of asset
        units = risk_amount / stop_distance
        
        # Convert to quote currency value
        position_value = units * entry_price
        
        # Cap at max capital per trade (e.g. 100% of capital)
        return min(capital, position_value)

    @staticmethod
    def calculate_risk_parity_size(
        capital: float,
        target_volatility: float,
        asset_volatility: float
    ) -> float:
        """
        Calculate position size for Risk Parity (equal risk contribution).
        
        Weight = Target Vol / Asset Vol
        """
        if asset_volatility <= 0:
            return 0.0
            
        weight = target_volatility / asset_volatility
        
        # Cap leverage at 1.0 (no leverage)
        capped_weight = min(1.0, weight)
        
        return capital * capped_weight

    @staticmethod
    def get_position_size(
        method: str,
        capital: float,
        price: float,
        **kwargs
    ) -> float:
        """
        Factory method to get position size based on method.
        """
        if method == "kelly":
            return PositionSizer.calculate_kelly_size(
                win_rate=kwargs.get("win_rate", 0.5),
                win_loss_ratio=kwargs.get("win_loss_ratio", 1.5),
                bankroll=capital,
                fraction=kwargs.get("kelly_fraction", 0.25)
            )
            
        elif method == "atr":
            return PositionSizer.calculate_atr_size(
                capital=capital,
                risk_per_trade_pct=kwargs.get("risk_per_trade_pct", 0.02),
                entry_price=price,
                atr=kwargs.get("atr", 0.0),
                atr_multiplier=kwargs.get("atr_multiplier", 2.0)
            )
            
        elif method == "risk_parity":
            return PositionSizer.calculate_risk_parity_size(
                capital=capital,
                target_volatility=kwargs.get("target_volatility", 0.02), # Daily vol target
                asset_volatility=kwargs.get("asset_volatility", 0.02)
            )
            
        else: # "fixed"
            # Default to fixed percentage or fixed amount
            risk_pct = kwargs.get("risk_per_trade_pct", 0.05) # Default 5% if fixed
            return capital * risk_pct
