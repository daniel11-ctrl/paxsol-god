import sys
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add current directory to path
sys.path.append(os.getcwd())

try:
    from app.signal_generator.strategies.pairs_trading import PairsTradingStrategy
    import pandas as pd
    import numpy as np

    logger.info("Imports successful")

    # Generate mock data
    logger.info("Generating mock data...")
    dates = pd.date_range(start="2023-01-01", periods=200, freq="D")
    
    np.random.seed(42)
    btc_prices = 20000 + np.cumsum(np.random.randn(200)) * 500
    eth_prices = btc_prices * 0.05 + np.random.randn(200) * 50
    sol_prices = 20 + np.cumsum(np.random.randn(200)) * 2
    
    prices_df = pd.DataFrame({
        "BTCUSDT": pd.Series(btc_prices, index=dates),
        "ETHUSDT": pd.Series(eth_prices, index=dates),
        "SOLUSDT": pd.Series(sol_prices, index=dates)
    })
    logger.info("Mock data generated")

    # Initialize strategy
    strategy = PairsTradingStrategy()
    logger.info("Strategy initialized")

    # Run scan
    logger.info("Running scan...")
    # strategy.find_cointegrated_pairs is now sync
    pairs = strategy.find_cointegrated_pairs(prices_df)
    logger.info(f"Scan complete. Found {len(pairs)} pairs")
    
    for p in pairs:
        logger.info(f"Pair: {p[0]}-{p[1]}, p-value: {p[2]}")

except Exception as e:
    logger.error(f"Error: {e}")
    import traceback
    traceback.print_exc()
