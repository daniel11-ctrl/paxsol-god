from __future__ import annotations

import time
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Deque, Dict, Optional, Tuple

import numpy as np
import pandas as pd

from app.signal_generator.data_collectors.price_collector import PriceCollector
from app.signal_generator.indicators.technical import TechnicalIndicators


@dataclass
class _OrderBookState:
    timestamp: float
    imbalance: float
    velocity: float


class FeatureEngineer:
    """
    Generate advanced microstructure-aware features for the signal engine.

    Combines order book analytics (microprice, slope, imbalance acceleration)
    with traditional technical indicators required by the ML model.
    """

    def __init__(
        self,
        price_collector: PriceCollector,
        depth_levels: int = 20,
        imbalance_history: int = 10,
        trend_window: int = 50,
        vwap_window: int = 50,
    ):
        self.price_collector = price_collector
        self.depth_levels = depth_levels
        self._imbalance_history: Dict[str, Deque[_OrderBookState]] = defaultdict(
            lambda: deque(maxlen=imbalance_history)
        )
        self._technical = TechnicalIndicators()
        self.trend_window = trend_window
        self.vwap_window = vwap_window
        self._min_time_delta = 1e-3

    def build_feature_payload(self, symbol: str, df: pd.DataFrame) -> Tuple[Dict, Dict]:
        """
        Create the indicator payload and ML feature vector for the provided symbol.

        Returns:
            indicators: Technical indicators for transparency / UI
            features: Numeric feature vector consumed by ML/risk engines
        """
        indicators = self._technical.calculate_all(df)
        order_book_features = self._compute_order_book_features(symbol)
        price_features = self._compute_price_action_features(df, indicators)

        features = {
            **order_book_features,
            **price_features,
        }

        features = self._sanitize_dict(features)

        # Provide backwards-compatible keys for existing consumers
        indicators.update(
            {
                "microprice": order_book_features.get("order_book_microprice"),
                "order_book_slope": order_book_features.get("order_book_slope"),
                "order_book_imbalance_acceleration": order_book_features.get(
                    "order_book_imbalance_acceleration"
                ),
                "order_book_imbalance": order_book_features.get("order_book_imbalance"),
                "vwap_position": price_features.get("vwap_position"),
                "trend_strength": price_features.get("trend_strength"),
            }
        )

        return self._sanitize_dict(indicators), features

    def _compute_order_book_features(self, symbol: str) -> Dict[str, float]:
        order_book = self.price_collector.get_order_book(symbol, limit=self.depth_levels)
        bids = order_book.get("bids", [])
        asks = order_book.get("asks", [])

        if not bids or not asks:
            return {
                "order_book_microprice": None,
                "order_book_microprice_deviation": None,
                "order_book_mid_price": None,
                "order_book_slope": None,
                "order_book_imbalance": None,
                "order_book_imbalance_velocity": None,
                "order_book_imbalance_acceleration": None,
            }

        bid_array = np.array(bids[: self.depth_levels])
        ask_array = np.array(asks[: self.depth_levels])

        bid_prices, bid_sizes = bid_array[:, 0], bid_array[:, 1]
        ask_prices, ask_sizes = ask_array[:, 0], ask_array[:, 1]

        best_bid_price, best_ask_price = bid_prices[0], ask_prices[0]
        mid_price = (best_bid_price + best_ask_price) / 2.0

        best_bid_volume = bid_sizes[0]
        best_ask_volume = ask_sizes[0]
        top_depth = best_bid_volume + best_ask_volume

        if top_depth > 0:
            microprice = (
                best_ask_price * best_bid_volume + best_bid_price * best_ask_volume
            ) / top_depth
        else:
            microprice = mid_price

        total_bid_volume = float(bid_sizes.sum())
        total_ask_volume = float(ask_sizes.sum())
        total_depth = total_bid_volume + total_ask_volume
        imbalance = (
            (total_bid_volume - total_ask_volume) / total_depth if total_depth > 0 else 0.0
        )

        slope = self._calculate_order_book_slope(
            bid_prices, bid_sizes, ask_prices, ask_sizes, mid_price
        )

        velocity, acceleration = self._update_imbalance_dynamics(symbol, imbalance)

        microprice_deviation = (
            (microprice - mid_price) / mid_price if mid_price > 0 else 0.0
        )

        return {
            "order_book_microprice": float(microprice),
            "order_book_microprice_deviation": float(microprice_deviation),
            "order_book_mid_price": float(mid_price),
            "order_book_slope": float(slope),
            "order_book_imbalance": float(imbalance),
            "order_book_imbalance_velocity": float(velocity),
            "order_book_imbalance_acceleration": float(acceleration),
            "order_book_total_bid_volume": float(total_bid_volume),
            "order_book_total_ask_volume": float(total_ask_volume),
            "order_book_top_depth": float(top_depth),
        }

    def _calculate_order_book_slope(
        self,
        bid_prices: np.ndarray,
        bid_sizes: np.ndarray,
        ask_prices: np.ndarray,
        ask_sizes: np.ndarray,
        mid_price: float,
    ) -> float:
        if mid_price <= 0:
            return 0.0

        bid_distances = np.maximum(bid_prices[0] - bid_prices, 0)
        ask_distances = np.maximum(ask_prices - ask_prices[0], 0)

        weighted_bid = float(np.dot(bid_distances, bid_sizes))
        weighted_ask = float(np.dot(ask_distances, ask_sizes))

        depth = float(bid_sizes.sum() + ask_sizes.sum())
        if depth <= 0:
            return 0.0

        slope = (weighted_ask - weighted_bid) / depth
        return slope / mid_price

    def _update_imbalance_dynamics(self, symbol: str, imbalance: float) -> Tuple[float, float]:
        now = time.time()
        history = self._imbalance_history[symbol]

        if history:
            prev_state = history[-1]
            dt = max(now - prev_state.timestamp, self._min_time_delta)
            velocity = (imbalance - prev_state.imbalance) / dt
            acceleration = (velocity - prev_state.velocity) / dt
        else:
            velocity = 0.0
            acceleration = 0.0

        history.append(_OrderBookState(timestamp=now, imbalance=imbalance, velocity=velocity))
        return velocity, acceleration

    def _compute_price_action_features(
        self, df: pd.DataFrame, indicators: Dict
    ) -> Dict[str, float]:
        features: Dict[str, float] = {}

        if df.empty:
            return {
                "returns_1h": None,
                "returns_24h": None,
                "volatility_1d": None,
                "vwap_position": None,
                "trend_strength": None,
                "rsi": indicators.get("rsi"),
            }

        current_price = float(indicators.get("current_price", df["close"].iloc[-1]))
        features["rsi"] = float(indicators.get("rsi")) if indicators.get("rsi") is not None else float("nan")

        returns_1h = (
            df["close"].pct_change().iloc[-1] if len(df) > 1 else np.nan
        )
        returns_24h = (
            df["close"].pct_change(periods=min(24, len(df) - 1)).iloc[-1]
            if len(df) > 24
            else np.nan
        )

        volatility_1d = (
            df["close"].pct_change().rolling(window=24).std().iloc[-1]
            if len(df) >= 24
            else np.nan
        )

        vwap_position = self._calculate_vwap_position(df, current_price)
        trend_strength = self._calculate_trend_strength(df)

        features.update(
            {
                "returns_1h": float(returns_1h) if not pd.isna(returns_1h) else None,
                "returns_24h": float(returns_24h) if not pd.isna(returns_24h) else None,
                "volatility_1d": float(volatility_1d)
                if not pd.isna(volatility_1d)
                else None,
                "vwap_position": float(vwap_position) if vwap_position is not None else None,
                "trend_strength": float(trend_strength) if trend_strength is not None else None,
            }
        )

        return features

    def _calculate_vwap_position(self, df: pd.DataFrame, current_price: float) -> float:
        lookback = min(self.vwap_window, len(df))
        if lookback == 0:
            return None

        window = df.tail(lookback)
        volume_sum = window["volume"].sum()
        if volume_sum == 0:
            return None

        vwap = float((window["close"] * window["volume"]).sum() / volume_sum)
        if vwap <= 0:
            return None

        return (current_price - vwap) / vwap

    def _calculate_trend_strength(self, df: pd.DataFrame) -> float:
        lookback = min(self.trend_window, len(df))
        if lookback < 5:
            return None

        window = df["close"].tail(lookback)
        x = np.arange(lookback)
        try:
            slope, _ = np.polyfit(x, window.values, 1)
        except np.linalg.LinAlgError:
            return None

        mean_price = window.mean()
        if mean_price == 0:
            return None

        return slope / mean_price

    @staticmethod
    def _sanitize_value(value):
        if value is None:
            return None
        if isinstance(value, dict):
            return {k: FeatureEngineer._sanitize_value(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [FeatureEngineer._sanitize_value(v) for v in value]
        if isinstance(value, (np.floating, np.integer)):
            value = float(value)
        if isinstance(value, float) and (np.isnan(value) or np.isinf(value)):
            return None
        return value

    def _sanitize_dict(self, data: Dict[str, Optional[float]]) -> Dict[str, Optional[float]]:
        return {key: self._sanitize_value(value) for key, value in data.items()}

