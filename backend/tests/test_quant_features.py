import pandas as pd

from app.signal_generator.features import FeatureEngineer
from app.signal_generator.risk import compute_profit_ratio, kelly_fraction
from app.signal_generator.backtester import SlippageModel


class DummyCollector:
    def __init__(self, books):
        self.books = books
        self.index = 0

    def get_order_book(self, symbol, limit=20):
        book = self.books[min(self.index, len(self.books) - 1)]
        self.index += 1
        return book


def test_feature_engineer_microprice_and_acceleration():
    order_books = [
        {
            "bids": [[100.0, 3.0], [99.8, 1.5]],
            "asks": [[100.2, 2.0], [100.4, 1.5]],
        },
        {
            "bids": [[100.1, 4.0], [99.9, 1.0]],
            "asks": [[100.3, 1.5], [100.5, 1.0]],
        },
    ]
    df = pd.DataFrame(
        {
            "open": [99.5, 100.1],
            "high": [100.5, 100.8],
            "low": [99.0, 99.8],
            "close": [100.0, 100.4],
            "volume": [150, 200],
        }
    )

    engineer = FeatureEngineer(DummyCollector(order_books))
    indicators, features = engineer.build_feature_payload("BTCUSDT", df)

    assert features["order_book_microprice"] is not None
    assert features["order_book_imbalance_acceleration"] == 0

    indicators, features_second = engineer.build_feature_payload("BTCUSDT", df)
    assert features_second["order_book_microprice"] != features["order_book_microprice"]
    assert features_second["order_book_imbalance_acceleration"] is not None


def test_kelly_fraction_and_profit_ratio():
    profit_ratio = compute_profit_ratio("BUY", 100.0, 98.0, 104.0)
    fraction = kelly_fraction(0.6, profit_ratio)
    assert profit_ratio == 2.0
    assert 0 < fraction <= 0.3

    zero_fraction = kelly_fraction(0.4, profit_ratio)
    assert zero_fraction == 0.0


def test_slippage_model_scales_with_liquidity():
    slippage = SlippageModel(base_spread=0.0001, impact_coefficient=0.5)
    high_liquidity_cost = slippage.estimate_cost(0.05, liquidity=10.0, spread=0.0002)
    low_liquidity_cost = slippage.estimate_cost(0.05, liquidity=0.5, spread=0.0002)
    assert low_liquidity_cost > high_liquidity_cost

