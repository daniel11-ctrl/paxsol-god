from typing import Dict, Optional
import pandas as pd
from app.config import settings
from app.signal_generator.data_collectors.price_collector import PriceCollector
from app.signal_generator.features import FeatureEngineer
from app.signal_generator.models import TradeSuccessModel
from app.signal_generator.risk import compute_profit_ratio, kelly_fraction


class SignalEngine:
    """Main signal generation engine"""
    
    def __init__(self, price_collector: PriceCollector, model: Optional[TradeSuccessModel] = None):
        self.price_collector = price_collector
        self.feature_engineer = FeatureEngineer(price_collector)
        self.model = model or TradeSuccessModel(
            model_path=settings.TRADE_MODEL_PATH,
            metadata_path=settings.TRADE_MODEL_METADATA_PATH,
        )
    
    def generate_signal(self, symbol: str) -> Optional[Dict]:
        """
        Generate trading signal for a symbol
        
        Returns:
            Signal dictionary with type, confidence, risk_score, entry, stop_loss, take_profit
        """
        # Get price data
        df = self.price_collector.get_klines(symbol, interval="1h", limit=200)
        
        if df.empty or len(df) < 50:
            return None
        
        # Calculate indicators and engineered features
        indicators, feature_vector = self.feature_engineer.build_feature_payload(symbol, df)
        current_price = indicators['current_price']
        
        if current_price is None:
            return None
        
        # Analyze indicators/features via ML model (with rule-based fallback)
        signal_evaluation = self._score_signal(indicators, feature_vector, df)
        
        if signal_evaluation is None:
            return None
        
        signal_type, win_probability, reasoning, metadata = signal_evaluation
        confidence = round(win_probability * 100, 2)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(df, indicators)
        
        # Calculate entry, stop loss, and take profit
        entry_price = current_price
        stop_loss, take_profit = self._calculate_levels(
            current_price, signal_type, indicators, risk_score
        )
        primary_take_profit = take_profit[0]["price"] if take_profit else None
        profit_ratio = compute_profit_ratio(signal_type, entry_price, stop_loss, primary_take_profit)
        kelly_stake = kelly_fraction(win_probability, profit_ratio)
        
        return {
            "symbol": symbol,
            "signal_type": signal_type,
            "confidence": confidence,
            "win_probability": win_probability,
            "risk_score": risk_score,
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "profit_ratio": profit_ratio,
            "kelly_fraction": kelly_stake,
            "reasoning": reasoning,
            "indicators": indicators,
            "features": feature_vector,
            "model_metadata": metadata,
        }
    
    def _score_signal(self, indicators: Dict, features: Dict, df: pd.DataFrame):
        probability = self.model.predict_probability(features)
        if probability is not None:
            signal_type = 'BUY' if probability >= 0.5 else 'SELL'
            win_probability = probability if signal_type == 'BUY' else 1 - probability
            reasoning = self._format_model_reasoning(signal_type, win_probability, features)
            return (
                signal_type,
                win_probability,
                reasoning,
                {
                    "model_probability": probability,
                    "feature_snapshot": {k: features.get(k) for k in self.model.feature_names},
                    "missing_features": [
                        name for name in self.model.feature_names if features.get(name) is None
                    ],
                    "model_metrics": self.model.metrics,
                },
            )
        
        # Fallback to rule-based logic if the model is not available
        fallback = self._legacy_indicator_consensus(indicators, df)
        if fallback is None:
            return None
        
        signal_type, confidence_pct, reasoning = fallback
        win_probability = max(0.05, min(0.95, confidence_pct / 100))
        return (
            signal_type,
            win_probability,
            f"[Fallback] {reasoning}",
            {
                "model_probability": None,
                "feature_snapshot": {k: features.get(k) for k in features},
                "missing_features": [],
                "model_metrics": self.model.metrics,
            },
        )
    
    def _format_model_reasoning(self, signal_type: str, win_probability: float, features: Dict) -> str:
        key_features = [
            ("order_book_imbalance", "order book imbalance"),
            ("vwap_position", "VWAP position"),
            ("trend_strength", "trend strength"),
            ("rsi", "RSI"),
        ]
        highlights = []
        for feature_key, label in key_features:
            value = features.get(feature_key)
            if value is None:
                continue
            highlights.append(f"{label}={value:.3f}")
        highlights_str = ", ".join(highlights[:4])
        return (
            f"XGBoost model favors {signal_type} (win probability {win_probability:.2%}). "
            f"Key drivers: {highlights_str}" if highlights_str else
            f"XGBoost model favors {signal_type} with win probability {win_probability:.2%}."
        )
    
    def _legacy_indicator_consensus(self, indicators: Dict, df: pd.DataFrame) -> Optional[tuple]:
        """
        Analyze indicators to determine signal type and confidence
        
        Returns:
            (signal_type, confidence, reasoning)
        """
        signals = []
        reasoning_parts = []
        
        # RSI analysis
        rsi = indicators.get('rsi')
        if rsi:
            if rsi < 30:
                signals.append(('BUY', 0.3, f"RSI oversold ({rsi:.2f})"))
            elif rsi > 70:
                signals.append(('SELL', 0.3, f"RSI overbought ({rsi:.2f})"))
        
        # MACD analysis
        macd_data = indicators.get('macd', {})
        macd = macd_data.get('macd')
        signal_line = macd_data.get('signal')
        histogram = macd_data.get('histogram')
        
        if macd and signal_line:
            if macd > signal_line and histogram and histogram > 0:
                signals.append(('BUY', 0.25, "MACD bullish crossover"))
            elif macd < signal_line and histogram and histogram < 0:
                signals.append(('SELL', 0.25, "MACD bearish crossover"))
        
        # Moving Average analysis
        sma_20 = indicators.get('sma_20')
        sma_50 = indicators.get('sma_50')
        current_price = indicators.get('current_price')
        
        if sma_20 and sma_50 and current_price:
            if current_price > sma_20 > sma_50:
                signals.append(('BUY', 0.2, "Price above MA20 and MA50"))
            elif current_price < sma_20 < sma_50:
                signals.append(('SELL', 0.2, "Price below MA20 and MA50"))
        
        # Bollinger Bands analysis
        bb = indicators.get('bollinger', {})
        bb_lower = bb.get('lower')
        bb_upper = bb.get('upper')
        
        if bb_lower and bb_upper and current_price:
            if current_price <= bb_lower:
                signals.append(('BUY', 0.15, "Price at lower Bollinger Band"))
            elif current_price >= bb_upper:
                signals.append(('SELL', 0.15, "Price at upper Bollinger Band"))
        
        # Aggregate signals
        if not signals:
            return None
        
        # Count buy vs sell signals
        buy_signals = [s for s in signals if s[0] == 'BUY']
        sell_signals = [s for s in signals if s[0] == 'SELL']
        
        if len(buy_signals) > len(sell_signals):
            signal_type = 'BUY'
            confidence = min(95, sum([s[1] for s in buy_signals]) * 100)
            reasoning = "; ".join([s[2] for s in buy_signals])
        elif len(sell_signals) > len(buy_signals):
            signal_type = 'SELL'
            confidence = min(95, sum([s[1] for s in sell_signals]) * 100)
            reasoning = "; ".join([s[2] for s in sell_signals])
        else:
            return None
        
        return (signal_type, round(confidence, 2), reasoning)
    
    def _calculate_risk_score(self, df: pd.DataFrame, indicators: Dict) -> int:
        """Calculate risk score (1-10, where 10 is highest risk)"""
        # Calculate volatility (ATR-like)
        high_low_range = (df['high'] - df['low']).rolling(window=14).mean().iloc[-1]
        current_price = indicators.get('current_price', df['close'].iloc[-1])
        
        volatility_pct = (high_low_range / current_price) * 100 if current_price > 0 else 0
        
        # Risk score based on volatility
        if volatility_pct < 1:
            risk = 2
        elif volatility_pct < 2:
            risk = 4
        elif volatility_pct < 3:
            risk = 6
        elif volatility_pct < 5:
            risk = 8
        else:
            risk = 10
        
        return min(10, max(1, risk))
    
    def _calculate_levels(self, entry_price: float, signal_type: str, 
                         indicators: Dict, risk_score: int) -> tuple:
        """
        Calculate stop loss and take profit levels
        
        Returns:
            (stop_loss, take_profit) where take_profit is a list of {price, percentage}
        """
        # Risk percentage based on risk score (higher risk = wider stops)
        risk_pct = risk_score * 0.5  # 0.5% to 5%
        reward_pct = risk_pct * 2  # 2:1 reward to risk ratio
        
        if signal_type == 'BUY':
            stop_loss = entry_price * (1 - risk_pct / 100)
            take_profit = [
                {"price": entry_price * (1 + reward_pct / 100), "percentage": 50},
                {"price": entry_price * (1 + reward_pct * 1.5 / 100), "percentage": 30},
                {"price": entry_price * (1 + reward_pct * 2 / 100), "percentage": 20}
            ]
        else:  # SELL
            stop_loss = entry_price * (1 + risk_pct / 100)
            take_profit = [
                {"price": entry_price * (1 - reward_pct / 100), "percentage": 50},
                {"price": entry_price * (1 - reward_pct * 1.5 / 100), "percentage": 30},
                {"price": entry_price * (1 - reward_pct * 2 / 100), "percentage": 20}
            ]
        
        return stop_loss, take_profit

