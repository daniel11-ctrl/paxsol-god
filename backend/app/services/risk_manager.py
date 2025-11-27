"""
Risk Manager for Pairs Trading
Centralized risk management with position limits and circuit breakers.
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class Position:
    """Represents an open pairs trading position."""
    symbol_a: str
    symbol_b: str
    entry_z_score: float
    entry_time: datetime
    capital_allocated: float
    quantity_a: float
    quantity_b: float
    signal: str  # "LONG_SPREAD" or "SHORT_SPREAD"

class RiskManager:
    """
    Centralized risk management for pairs trading.
    """
    
    def __init__(
        self,
        max_positions: int = 3,
        max_capital_per_pair: float = 1000.0,
        max_total_capital: float = 3000.0,
        max_drawdown_pct: float = 0.10,
        circuit_breaker_losses: int = 3
    ):
        self.max_positions = max_positions
        self.max_capital_per_pair = max_capital_per_pair
        self.max_total_capital = max_total_capital
        self.max_drawdown_pct = max_drawdown_pct
        self.circuit_breaker_losses = circuit_breaker_losses
        
        self.open_positions: Dict[str, Position] = {}
        self.consecutive_losses = 0
        self.total_pnl = 0.0
        self.peak_capital = max_total_capital
        self.circuit_breaker_active = False
        
    def can_open_position(self, symbol_a: str, symbol_b: str, capital: float) -> tuple[bool, str]:
        """
        Check if a new position can be opened.
        
        Returns:
            (can_open, reason)
        """
        pair_key = f"{symbol_a}-{symbol_b}"
        
        # Check circuit breaker
        if self.circuit_breaker_active:
            return False, "Circuit breaker active"
        
        # Check if pair already has open position
        if pair_key in self.open_positions:
            return False, f"Position already open for {pair_key}"
        
        # Check max positions
        if len(self.open_positions) >= self.max_positions:
            return False, f"Max positions reached ({self.max_positions})"
        
        # Check capital limits
        if capital > self.max_capital_per_pair:
            return False, f"Capital exceeds max per pair ({self.max_capital_per_pair})"
        
        total_allocated = sum(p.capital_allocated for p in self.open_positions.values())
        if total_allocated + capital > self.max_total_capital:
            return False, f"Total capital limit exceeded ({self.max_total_capital})"
        
        # Check drawdown
        current_capital = self.peak_capital + self.total_pnl
        drawdown = (self.peak_capital - current_capital) / self.peak_capital
        if drawdown > self.max_drawdown_pct:
            return False, f"Max drawdown exceeded ({drawdown:.1%})"
        
        return True, "OK"
    
    def open_position(
        self,
        symbol_a: str,
        symbol_b: str,
        entry_z_score: float,
        capital: float,
        quantity_a: float,
        quantity_b: float,
        signal: str
    ) -> bool:
        """
        Register a new open position.
        
        Returns:
            True if position opened successfully
        """
        can_open, reason = self.can_open_position(symbol_a, symbol_b, capital)
        
        if not can_open:
            logger.warning(f"Cannot open position: {reason}")
            return False
        
        pair_key = f"{symbol_a}-{symbol_b}"
        position = Position(
            symbol_a=symbol_a,
            symbol_b=symbol_b,
            entry_z_score=entry_z_score,
            entry_time=datetime.now(),
            capital_allocated=capital,
            quantity_a=quantity_a,
            quantity_b=quantity_b,
            signal=signal
        )
        
        self.open_positions[pair_key] = position
        logger.info(f"Opened position: {pair_key} with Z-score {entry_z_score:.2f}")
        return True
    
    def close_position(self, symbol_a: str, symbol_b: str, pnl: float) -> bool:
        """
        Close a position and update P&L tracking.
        
        Args:
            symbol_a: First symbol
            symbol_b: Second symbol
            pnl: Profit/Loss from the trade
            
        Returns:
            True if position closed successfully
        """
        pair_key = f"{symbol_a}-{symbol_b}"
        
        if pair_key not in self.open_positions:
            logger.warning(f"No open position for {pair_key}")
            return False
        
        position = self.open_positions.pop(pair_key)
        
        # Update P&L tracking
        self.total_pnl += pnl
        
        # Update peak capital
        current_capital = self.peak_capital + self.total_pnl
        if current_capital > self.peak_capital:
            self.peak_capital = current_capital
        
        # Track consecutive losses
        if pnl < 0:
            self.consecutive_losses += 1
            logger.warning(f"Loss recorded. Consecutive losses: {self.consecutive_losses}")
            
            # Trigger circuit breaker
            if self.consecutive_losses >= self.circuit_breaker_losses:
                self.circuit_breaker_active = True
                logger.error(f"CIRCUIT BREAKER ACTIVATED after {self.consecutive_losses} losses")
        else:
            self.consecutive_losses = 0  # Reset on win
        
        logger.info(f"Closed position: {pair_key} with P&L: ${pnl:.2f}")
        return True
    
    def check_stop_loss(self, symbol_a: str, symbol_b: str, current_z_score: float) -> bool:
        """
        Check if stop-loss should be triggered for a position.
        
        Args:
            symbol_a: First symbol
            symbol_b: Second symbol
            current_z_score: Current Z-score
            
        Returns:
            True if stop-loss triggered
        """
        pair_key = f"{symbol_a}-{symbol_b}"
        
        if pair_key not in self.open_positions:
            return False
        
        position = self.open_positions[pair_key]
        
        # Exit if Z-score moves against us by 1.5 standard deviations
        z_score_change = abs(current_z_score - position.entry_z_score)
        if z_score_change > 1.5:
            logger.warning(f"Stop-loss triggered for {pair_key}: Z-score moved {z_score_change:.2f}")
            return True
        
        return False
    
    def reset_circuit_breaker(self):
        """Manually reset the circuit breaker."""
        self.circuit_breaker_active = False
        self.consecutive_losses = 0
        logger.info("Circuit breaker reset")
    
    def get_status(self) -> Dict:
        """Get current risk management status."""
        current_capital = self.peak_capital + self.total_pnl
        drawdown = (self.peak_capital - current_capital) / self.peak_capital if self.peak_capital > 0 else 0
        
        return {
            "open_positions": len(self.open_positions),
            "max_positions": self.max_positions,
            "total_pnl": self.total_pnl,
            "current_capital": current_capital,
            "peak_capital": self.peak_capital,
            "drawdown_pct": drawdown,
            "consecutive_losses": self.consecutive_losses,
            "circuit_breaker_active": self.circuit_breaker_active,
            "positions": [
                {
                    "pair": f"{p.symbol_a}-{p.symbol_b}",
                    "entry_z_score": p.entry_z_score,
                    "capital": p.capital_allocated,
                    "signal": p.signal,
                    "entry_time": p.entry_time.isoformat()
                }
                for p in self.open_positions.values()
            ]
        }


# Global instance
_risk_manager = None

def get_risk_manager() -> RiskManager:
    """Get or create the global risk manager instance."""
    global _risk_manager
    if _risk_manager is None:
        _risk_manager = RiskManager()
    return _risk_manager
