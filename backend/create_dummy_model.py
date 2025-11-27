import pandas as pd
import numpy as np
from xgboost import XGBClassifier
import json
from pathlib import Path
import os

# Define paths
model_path = Path("./models/trade_success_xgb.json")
metadata_path = Path("./models/trade_success_xgb.meta.json")

# Ensure directories exist
model_path.parent.mkdir(parents=True, exist_ok=True)

# Define features (must match DEFAULT_FEATURES in trade_model.py)
features = [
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

# Generate random dummy data
n_samples = 100
X = pd.DataFrame(np.random.randn(n_samples, len(features)), columns=features)
y = np.random.randint(0, 2, n_samples)

# Train model
print("Training dummy model...")
model = XGBClassifier(n_estimators=10, max_depth=2)
model.fit(X, y)

# Save model
print(f"Saving model to {model_path}...")
model.save_model(model_path)

# Save metadata
metadata = {
    "feature_names": features,
    "metrics": {"accuracy": 0.5}
}
print(f"Saving metadata to {metadata_path}...")
with open(metadata_path, "w") as f:
    json.dump(metadata, f, indent=2)

print("Done!")
