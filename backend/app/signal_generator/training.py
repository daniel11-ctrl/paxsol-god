from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Optional

import pandas as pd

from app.config import settings
from app.signal_generator.backtester import WalkForwardAnalyzer, WalkForwardConfig
from app.signal_generator.models import TradeSuccessModel


def _ensure_columns(df: pd.DataFrame, required: List[str]) -> None:
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Dataset missing required columns: {', '.join(missing)}")


def train_with_walk_forward(
    dataset_path: Path,
    target_column: str,
    forward_return_column: str,
    timestamp_column: str,
    train_window: int,
    test_window: int,
    step_size: Optional[int],
    feature_columns: Optional[List[str]] = None,
    output_dir: Optional[Path] = None,
) -> dict:
    output_dir = output_dir or settings.MODEL_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(dataset_path)
    if timestamp_column in df.columns:
        df[timestamp_column] = pd.to_datetime(df[timestamp_column])

    feature_columns = feature_columns or TradeSuccessModel.DEFAULT_FEATURES
    required_columns = feature_columns + [target_column, forward_return_column, timestamp_column]
    _ensure_columns(df, required_columns)

    config = WalkForwardConfig(
        train_window=train_window,
        test_window=test_window,
        step_size=step_size,
    )

    analyzer = WalkForwardAnalyzer(
        feature_columns=feature_columns,
        target_column=target_column,
        forward_return_column=forward_return_column,
        timestamp_column=timestamp_column,
    )

    wf_result = analyzer.run(df, config)

    model_path = output_dir / settings.TRADE_MODEL_PATH.name
    metadata_path = output_dir / settings.TRADE_MODEL_METADATA_PATH.name

    model = TradeSuccessModel(
        model_path=model_path,
        metadata_path=metadata_path,
        load_existing=False,
    )
    model.metrics = wf_result.get("aggregate", {})
    model.train(df, target_column, feature_columns)
    model.save()

    predictions_path = output_dir / "walk_forward_predictions.csv"
    metrics_path = output_dir / "walk_forward_metrics.json"

    pd.DataFrame(wf_result["predictions"]).to_csv(predictions_path, index=False)
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "aggregate": wf_result.get("aggregate"),
                "folds": wf_result.get("folds"),
            },
            f,
            indent=2,
            default=str,
        )

    return {
        "model_path": str(model_path),
        "metadata_path": str(metadata_path),
        "predictions_path": str(predictions_path),
        "metrics_path": str(metrics_path),
        "aggregate_metrics": wf_result.get("aggregate"),
    }


def _parse_feature_list(raw: Optional[str]) -> Optional[List[str]]:
    if not raw:
        return None
    return [item.strip() for item in raw.split(",") if item.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the trade success model with walk-forward validation.")
    parser.add_argument("--dataset", type=Path, required=True, help="CSV path containing features and targets.")
    parser.add_argument("--target-column", type=str, default="target_success", help="Column representing trade success (0/1).")
    parser.add_argument("--forward-return-column", type=str, default="forward_return", help="Column with realized forward returns.")
    parser.add_argument("--timestamp-column", type=str, default="timestamp", help="Timestamp column used for ordering.")
    parser.add_argument("--train-window", type=int, default=500, help="Number of rows in each training window.")
    parser.add_argument("--test-window", type=int, default=100, help="Number of rows in each test window.")
    parser.add_argument("--step-size", type=int, default=None, help="Step size between folds (defaults to test window).")
    parser.add_argument("--features", type=str, default=None, help="Comma-separated list of feature column names.")
    parser.add_argument("--output-dir", type=Path, default=None, help="Directory to write model artifacts.")

    args = parser.parse_args()
    feature_columns = _parse_feature_list(args.features)

    results = train_with_walk_forward(
        dataset_path=args.dataset,
        target_column=args.target_column,
        forward_return_column=args.forward_return_column,
        timestamp_column=args.timestamp_column,
        train_window=args.train_window,
        test_window=args.test_window,
        step_size=args.step_size,
        feature_columns=feature_columns,
        output_dir=args.output_dir,
    )

    print("Training complete. Artifacts written to:")
    for key, value in results.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()

