"""
Advanced Risk Management Module
Implements dynamic stop losses, trailing stops, and profit taking strategies.
"""
import logging
from typing import Dict, Optional, Tuple
import pandas as pd

logger = logging.getLogger(__name__)

class AdvancedRiskManager:
    """
    Handles advanced risk management logic including dynamic stops and exits.
    """
    
    def __init__(self):
        pass
        
    def calculate_dynamic_stop_loss(
        self,
        entry_price: float,
        signal_type: str,
        method: str = "fixed",
        **kwargs
    ) -> float:
        """
        Calculate stop loss price based on selected method.
        """
        if method == "atr":
            atr = kwargs.get("atr", 0.0)
            multiplier = kwargs.get("atr_multiplier", 2.0)
            
            if atr <= 0:
                # Fallback to fixed percentage if ATR invalid
                return self._calculate_fixed_stop(entry_price, signal_type, kwargs.get("stop_loss_pct", 2.0))
                
            stop_distance = atr * multiplier
            
            if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
                return entry_price - stop_distance
            else:
                return entry_price + stop_distance
                
        elif method == "chandelier":
            # Chandelier exit logic usually requires highest high/lowest low
            # Here we calculate initial stop, trailing logic handles updates
            atr = kwargs.get("atr", 0.0)
            multiplier = kwargs.get("atr_multiplier", 3.0)
            
            if atr <= 0:
                return self._calculate_fixed_stop(entry_price, signal_type, kwargs.get("stop_loss_pct", 2.0))
                
            stop_distance = atr * multiplier
            
            if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
                return entry_price - stop_distance
            else:
                return entry_price + stop_distance
                
        else: # "fixed"
            pct = kwargs.get("stop_loss_pct", 2.0)
            return self._calculate_fixed_stop(entry_price, signal_type, pct)
    
    def _calculate_fixed_stop(self, entry_price: float, signal_type: str, pct: float) -> float:
        """Calculate fixed percentage stop loss."""
        if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
            return entry_price * (1 - pct / 100)
        else:
            return entry_price * (1 + pct / 100)

    def update_trailing_stop(
        self,
        current_price: float,
        current_stop: float,
        signal_type: str,
        method: str = "percent",
        **kwargs
    ) -> float:
        """
        Update trailing stop level based on price movement.
        Only moves stop in favor of the trade.
        """
        new_stop = current_stop
        
        if method == "percent":
            trail_pct = kwargs.get("trailing_stop_pct", 1.0)
            
            if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
                potential_stop = current_price * (1 - trail_pct / 100)
                if potential_stop > current_stop:
                    new_stop = potential_stop
            else:
                potential_stop = current_price * (1 + trail_pct / 100)
                if potential_stop < current_stop:
                    new_stop = potential_stop
                    
        elif method == "atr":
            atr = kwargs.get("atr", 0.0)
            multiplier = kwargs.get("atr_multiplier", 2.0)
            
            if atr > 0:
                if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
                    potential_stop = current_price - (atr * multiplier)
                    if potential_stop > current_stop:
                        new_stop = potential_stop
                else:
                    potential_stop = current_price + (atr * multiplier)
                    if potential_stop < current_stop:
                        new_stop = potential_stop
                        
        return new_stop

    def check_take_profit(
        self,
        current_price: float,
        entry_price: float,
        signal_type: str,
        strategy: str = "single",
        **kwargs
    ) -> Tuple[bool, str, float]:
        """
        Check if take profit conditions are met.
        Returns: (should_exit, exit_type, quantity_pct)
        """
        if strategy == "single":
            tp_price = kwargs.get("tp_price", 0.0)
            if tp_price <= 0:
                return False, "", 0.0
                
            if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
                if current_price >= tp_price:
                    return True, "TAKE_PROFIT_FULL", 1.0
            else:
                if current_price <= tp_price:
                    return True, "TAKE_PROFIT_FULL", 1.0
                    
        elif strategy == "scaled":
            # Check multiple TP levels
            # levels format: [(price_multiplier, quantity_pct), ...] e.g. [(1.0, 0.25), (2.0, 0.25)]
            # Here we assume levels are pre-calculated prices passed in
            tp_levels = kwargs.get("tp_levels", []) # List of (price, qty_pct, executed_bool)
            
            for i, (price, qty_pct, executed) in enumerate(tp_levels):
                if executed:
                    continue
                    
                hit = False
                if signal_type in ["BUY", "LONG", "LONG_SPREAD"]:
                    if current_price >= price:
                        hit = True
                else:
                    if current_price <= price:
                        hit = True
                        
                if hit:
                    return True, f"TAKE_PROFIT_LEVEL_{i+1}", qty_pct
                    
        return False, "", 0.0
