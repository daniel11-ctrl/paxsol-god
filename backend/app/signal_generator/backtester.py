from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from app.signal_generator.models import TradeSuccessModel
from app.signal_generator.risk import kelly_fraction


@dataclass
class WalkForwardConfig:
    train_window: int
    test_window: int
    step_size: Optional[int] = None


class SlippageModel:
    """
    Simple volume-impact based slippage model.
    """

    def __init__(self, base_spread: float = 0.0002, impact_coefficient: float = 0.5):
        self.base_spread = base_spread
        self.impact_coefficient = impact_coefficient

    def estimate_cost(
        self,
        position_fraction: float,
        liquidity: Optional[float],
        spread: Optional[float] = None,
    ) -> float:
        spread_component = spread if spread is not None else self.base_spread
        if liquidity is None or liquidity <= 0:
            return spread_component * 2

        depth_ratio = min(position_fraction / max(liquidity, 1e-6), 5.0)
        impact = depth_ratio * self.impact_coefficient * spread_component
        return spread_component + impact


class WalkForwardAnalyzer:
    """
    Performs walk-forward training and backtesting with slippage adjustments.
    """

    def __init__(
        self,
        feature_columns: List[str],
        target_column: str,
        forward_return_column: str,
        timestamp_column: str = "timestamp",
        profit_ratio_column: str = "profit_ratio",
        initial_capital: float = 1.0,
        slippage_model: Optional[SlippageModel] = None,
    ):
        self.feature_columns = feature_columns
        self.target_column = target_column
        self.forward_return_column = forward_return_column
        self.timestamp_column = timestamp_column
        self.profit_ratio_column = profit_ratio_column
        self.initial_capital = initial_capital
        self.slippage_model = slippage_model or SlippageModel()

    def run(
        self,
        dataframe: pd.DataFrame,
        config: WalkForwardConfig,
        model_params: Optional[Dict] = None,
    ) -> Dict:
        df = dataframe.sort_values(self.timestamp_column).reset_index(drop=True)
        metrics_per_fold: List[Dict[str, float]] = []
        predictions: List[Dict] = []

        step = config.step_size or config.test_window
        index = config.train_window

        while index + config.test_window <= len(df):
            train_start = index - config.train_window
            train_df = df.iloc[train_start:index]
            test_df = df.iloc[index:index + config.test_window]

            model = TradeSuccessModel(load_existing=False)
            model.train(train_df, self.target_column, self.feature_columns, **(model_params or {}))

            fold_metrics, fold_predictions = self._evaluate_fold(model, test_df)
            model_metrics = model.get_feature_importance()
            fold_metrics["feature_importance"] = model_metrics

            metrics_per_fold.append(fold_metrics)
            predictions.extend(fold_predictions)

            index += step

        aggregate_metrics = self._aggregate_metrics(metrics_per_fold)

        return {
            "folds": metrics_per_fold,
            "aggregate": aggregate_metrics,
            "predictions": predictions,
        }

    def _evaluate_fold(
        self,
        model: TradeSuccessModel,
        test_df: pd.DataFrame,
    ) -> (Dict[str, float], List[Dict]):
        capital = self.initial_capital
        equity_curve = [capital]
        trade_returns: List[float] = []
        fold_predictions: List[Dict] = []

        gross_profit = 0.0
        gross_loss = 0.0

        for _, row in test_df.iterrows():
            feature_values = {col: row.get(col) for col in self.feature_columns}
            probability = model.predict_probability(feature_values)
            if probability is None:
                continue

            direction = 1 if probability >= 0.5 else -1
            win_probability = probability if direction > 0 else 1 - probability

            profit_ratio = row.get(self.profit_ratio_column)
            if profit_ratio is None or profit_ratio <= 0:
                profit_ratio = 2.0  # default assumption

            position_fraction = kelly_fraction(win_probability, profit_ratio)
            if position_fraction <= 0:
                continue

            liquidity = row.get("order_book_top_depth") or row.get("order_book_total_bid_volume")
            spread_proxy = abs(row.get("order_book_microprice_deviation", 0.0)) or None
            slippage_cost = self.slippage_model.estimate_cost(position_fraction, liquidity, spread_proxy)

            forward_return = row.get(self.forward_return_column)
            if forward_return is None:
                continue

            realized_return = direction * forward_return - slippage_cost
            trade_pnl = capital * position_fraction * realized_return
            capital += trade_pnl
            equity_curve.append(capital)
            trade_returns.append(trade_pnl)

            if trade_pnl > 0:
                gross_profit += trade_pnl
            else:
                gross_loss += trade_pnl

            fold_predictions.append(
                {
                    "timestamp": row.get(self.timestamp_column),
                    "probability": probability,
                    "direction": "BUY" if direction > 0 else "SELL",
                    "win_probability": win_probability,
                    "position_fraction": position_fraction,
                    "slippage_cost": slippage_cost,
                    "realized_return": realized_return,
                    "profit_ratio": profit_ratio,
                }
            )

        profit_factor = (
            (gross_profit / abs(gross_loss)) if gross_loss < 0 else float("inf")
        )

        equity_array = np.array(equity_curve)
        running_max = np.maximum.accumulate(equity_array)
        drawdowns = (equity_array - running_max) / running_max
        max_drawdown = float(drawdowns.min()) if len(drawdowns) else 0.0

        total_return = float((equity_array[-1] / equity_array[0]) - 1) if len(equity_array) > 1 else 0.0

        metrics = {
            "trades": len(trade_returns),
            "profit_factor": float(profit_factor) if not np.isinf(profit_factor) else float("inf"),
            "max_drawdown": max_drawdown,
            "total_return": total_return,
        }

        return metrics, fold_predictions

    def _aggregate_metrics(self, folds: List[Dict[str, float]]) -> Dict[str, float]:
        if not folds:
            return {
                "trades": 0,
                "profit_factor": 0.0,
                "max_drawdown": 0.0,
                "total_return": 0.0,
            }

        profit_factors = [fold["profit_factor"] for fold in folds if fold["profit_factor"] not in (None, float("inf"))]
        max_drawdowns = [fold["max_drawdown"] for fold in folds]
        total_trades = sum(fold.get("trades", 0) for fold in folds)
        total_returns = [fold.get("total_return", 0.0) for fold in folds]

        aggregate = {
            "trades": total_trades,
            "profit_factor": float(np.mean(profit_factors)) if profit_factors else float("inf"),
            "max_drawdown": float(np.min(max_drawdowns)) if max_drawdowns else 0.0,
            "total_return": float(np.mean(total_returns)),
        }
        return aggregate

