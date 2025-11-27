from __future__ import annotations

from typing import Optional


def compute_profit_ratio(
    signal_type: str,
    entry_price: float,
    stop_loss: float,
    take_profit_price: float,
) -> Optional[float]:
    """
    Calculate the reward-to-risk profit ratio for the first take-profit target.
    """
    if not all([signal_type, entry_price, stop_loss, take_profit_price]):
        return None

    try:
        if signal_type == "BUY":
            risk = entry_price - stop_loss
            reward = take_profit_price - entry_price
        else:
            risk = stop_loss - entry_price
            reward = entry_price - take_profit_price

        if risk <= 0 or reward <= 0:
            return None

        return reward / risk
    except Exception:
        return None


def kelly_fraction(
    win_probability: Optional[float],
    profit_ratio: Optional[float],
    max_fraction: float = 0.3,
) -> float:
    """
    Compute the Kelly Criterion fraction with sensible clipping.
    """
    if win_probability is None or profit_ratio is None or profit_ratio <= 0:
        return 0.0

    stake = (win_probability - (1.0 - win_probability)) / profit_ratio
    if stake <= 0:
        return 0.0

    return min(max_fraction, float(stake))

