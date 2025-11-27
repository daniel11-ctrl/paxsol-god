from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from xgboost import XGBClassifier


class TradeSuccessModel:
    """
    Gradient Boosting model (XGBoost) that scores the probability a trade succeeds.

    The model is designed to operate with microstructure + technical features and
    replaces the previous rule-based confirmation logic.
    """

    DEFAULT_FEATURES: List[str] = [
        "order_book_imbalance",
        "order_book_microprice_deviation",
        "order_book_slope",
        "rsi",
        "vwap_position",
        "trend_strength",
        "returns_1h",
        "returns_24h",
        "volatility_1d",
    ]

    def __init__(
        self,
        model_path: Optional[Path] = None,
        metadata_path: Optional[Path] = None,
        load_existing: bool = True,
    ):
        self.model_path = Path(model_path or Path("./models/trade_success_xgb.json"))
        self.metadata_path = Path(
            metadata_path
            or self.model_path.with_suffix(".meta.json")
        )
        self.model: Optional[XGBClassifier] = None
        self.feature_names: List[str] = self.DEFAULT_FEATURES.copy()
        self.metrics: Dict[str, float] = {}
        self.is_trained: bool = False

        self._ensure_directories()
        if load_existing:
            self._load_if_available()

    def predict_probability(self, features: Dict[str, Optional[float]]) -> Optional[float]:
        if not self.is_trained or not self.model:
            return None

        vector, missing_features = self._prepare_feature_vector(features)
        if vector is None:
            return None

        probabilities = self.model.predict_proba(vector)
        probability = float(probabilities[0][1])

        if missing_features:
            missing_ratio = len(missing_features) / len(self.feature_names)
            # Penalize probability if we had to impute too many features
            probability *= max(0.0, 1.0 - missing_ratio * 0.2)

        return probability

    def train(
        self,
        dataset: pd.DataFrame,
        target_column: str,
        feature_columns: Optional[List[str]] = None,
        **xgb_params,
    ) -> Dict[str, float]:
        feature_columns = feature_columns or self.DEFAULT_FEATURES
        self.feature_names = feature_columns

        X = dataset[feature_columns].astype(float).fillna(0.0)
        y = dataset[target_column].astype(int)

        params = {
            "n_estimators": 400,
            "learning_rate": 0.05,
            "max_depth": 4,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "gamma": 0.0,
            "reg_lambda": 1.0,
            "reg_alpha": 0.0,
            "random_state": 42,
            "eval_metric": "logloss",
            **xgb_params,
        }

        self.model = XGBClassifier(**params)
        self.model.fit(X, y)
        self.is_trained = True

        return self.get_feature_importance()

    def get_feature_importance(self) -> Dict[str, float]:
        if not self.model or not self.is_trained:
            return {}
        importances = self.model.feature_importances_
        return {feature: float(weight) for feature, weight in zip(self.feature_names, importances)}

    def save(self) -> None:
        if not self.model or not self.is_trained:
            return
        self.model.save_model(self.model_path)
        metadata = {
            "feature_names": self.feature_names,
            "metrics": self.metrics,
        }
        with open(self.metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

    def walk_forward_validate(
        self,
        dataframe: pd.DataFrame,
        config,
        target_column: str,
        forward_return_column: str,
        feature_columns: Optional[List[str]] = None,
        model_params: Optional[Dict] = None,
    ) -> Dict:
        """
        Run walk-forward analysis and update stored metrics.
        """
        from app.signal_generator.backtester import WalkForwardAnalyzer

        feature_columns = feature_columns or self.feature_names
        analyzer = WalkForwardAnalyzer(
            feature_columns=feature_columns,
            target_column=target_column,
            forward_return_column=forward_return_column,
        )
        result = analyzer.run(dataframe, config, model_params=model_params)
        self.metrics = result.get("aggregate", {})
        return result

    def _load_if_available(self) -> None:
        if not self.model_path.exists():
            return

        self.model = XGBClassifier()
        self.model.load_model(self.model_path)
        self.is_trained = True
        self._load_metadata()

    def _load_metadata(self) -> None:
        if not self.metadata_path.exists():
            return
        with open(self.metadata_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)
        self.feature_names = metadata.get("feature_names", self.DEFAULT_FEATURES.copy())
        self.metrics = metadata.get("metrics", {})

    def _ensure_directories(self) -> None:
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        self.metadata_path.parent.mkdir(parents=True, exist_ok=True)

    def _prepare_feature_vector(
        self, features: Dict[str, Optional[float]]
    ) -> Tuple[np.ndarray, List[str]]:
        vector = []
        missing = []
        for name in self.feature_names:
            value = features.get(name)
            if value is None or (isinstance(value, float) and (np.isnan(value) or np.isinf(value))):
                missing.append(name)
                value = 0.0
            vector.append(float(value))

        if not vector:
            return None, missing

        array = np.array([vector], dtype=float)
        return array, missing

