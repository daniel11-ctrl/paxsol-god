from typing import Dict, List, Optional
import pandas as pd
from app.signal_generator.data_collectors.price_collector import PriceCollector
from app.config import settings


class BacktestService:
    def __init__(self):
        self.collector = PriceCollector(
            api_key=settings.BINANCE_API_KEY,
            api_secret=settings.BINANCE_API_SECRET
        )
        self._hft = None
        for name in ("hftbacktest", "py_hftbacktest"):
            try:
                self._hft = __import__(name)
                break
            except Exception:
                continue

    def run(self, symbol: str, strategy: str = "momentum", interval: str = "1h", window: int = 500) -> Dict:
        if self._hft is not None:
            try:
                return self._run_hft(symbol, strategy, interval, window)
            except Exception:
                pass
        df = self.collector.get_klines(symbol.upper(), interval=interval, limit=window)
        if df.empty or len(df) < 50:
            return {"trades": 0, "win_rate": 0.0, "pnl": 0.0, "max_drawdown": 0.0, "ratio": 0.0}
        df = df.copy()
        df["ret"] = df["close"].pct_change().fillna(0.0)

        if strategy == "momentum":
            df["sma20"] = df["close"].rolling(20).mean()
            df["sma50"] = df["close"].rolling(50).mean()
            df["signal"] = (df["sma20"] > df["sma50"]).astype(int)
        elif strategy == "mean_reversion":
            # RSI calculation (simple)
            delta = df["close"].diff()
            up = delta.clip(lower=0)
            down = -1 * delta.clip(upper=0)
            roll = 14
            rs = up.rolling(roll).mean() / down.rolling(roll).mean().replace(0, pd.NA)
            df["rsi"] = 100 - (100 / (1 + rs))
            df["signal"] = ((df["rsi"] < 30).astype(int) - (df["rsi"] > 70).astype(int))
        else:
            df["signal"] = 0

        df["position"] = df["signal"].shift().fillna(0)
        long = df["position"] == 1
        short = df["position"] == -1
        strat_ret = (df["ret"] * long) - (df["ret"] * short)
        df["equity"] = (1 + strat_ret).cumprod()
        # Trades approximated by signal changes
        changes = df["position"].diff().fillna(0).ne(0)
        trades = int(changes.sum())
        # Win rate: positive-return bars under position (approx)
        wins = int(((strat_ret > 0) & (df["position"] != 0)).sum())
        total = int((df["position"] != 0).sum())
        win_rate = float(wins / total) if total > 0 else 0.0
        pnl = float(df["equity"].iloc[-1] - 1.0)
        peak = df["equity"].cummax()
        drawdown = (df["equity"] / peak - 1.0)
        max_dd = float(drawdown.min())
        avg_win = float(strat_ret[strat_ret > 0].mean()) if (strat_ret > 0).any() else 0.0
        avg_loss = float(abs(strat_ret[strat_ret < 0].mean())) if (strat_ret < 0).any() else 0.0
        ratio = float(avg_win / avg_loss) if avg_loss > 0 else 0.0
        return {
            "trades": trades,
            "win_rate": round(win_rate * 100, 2),
            "pnl": round(pnl, 4),
            "max_drawdown": round(max_dd * 100, 2),
            "ratio": round(ratio, 2),
        }

    def _run_hft(self, symbol: str, strategy: str, interval: str, window: int) -> Dict:
        df = self.collector.get_klines(symbol.upper(), interval=interval, limit=window)
        if df.empty or len(df) < 50:
            return {"trades": 0, "win_rate": 0.0, "pnl": 0.0, "max_drawdown": 0.0, "ratio": 0.0}
        if hasattr(self._hft, "backtest"):
            res = self._hft.backtest(df)
            trades = int(res.get("trades", 0))
            win_rate = float(res.get("win_rate", 0.0))
            pnl = float(res.get("pnl", 0.0))
            max_dd = float(res.get("max_drawdown", 0.0))
            ratio = float(res.get("ratio", 0.0))
            return {
                "trades": trades,
                "win_rate": round(win_rate * 100 if win_rate <= 1.0 else win_rate, 2),
                "pnl": round(pnl, 4),
                "max_drawdown": round(max_dd * 100 if max_dd >= -1.0 and max_dd <= 1.0 else max_dd, 2),
                "ratio": round(ratio, 2),
            }
        return {"trades": 0, "win_rate": 0.0, "pnl": 0.0, "max_drawdown": 0.0, "ratio": 0.0}

    def optimize(self, symbol: str) -> Dict:
        candidates: List[Dict] = []
        for strategy in ["momentum", "mean_reversion"]:
            for interval in ["1h", "4h", "1d"]:
                metrics = self.run(symbol, strategy=strategy, interval=interval, window=500)
                score = (metrics.get("pnl", 0.0)) - max(0.0, metrics.get("max_drawdown", 0.0)) * 0.5 + (metrics.get("win_rate", 0.0)) * 0.01
                candidates.append({"strategy": strategy, "interval": interval, "metrics": metrics, "score": score})
        best = max(candidates, key=lambda x: x["score"]) if candidates else {"strategy": "momentum", "interval": "1h", "metrics": {}}
        # Suggest base capital scaling by risk (inverse of drawdown)
        dd = best["metrics"].get("max_drawdown", 0.0) or 0.0
        base_capital = 1000.0 if dd >= 50 else 2000.0 if dd < 20 else 1500.0
        return {"symbol": symbol.upper(), "recommendation": {"strategy": best["strategy"], "interval_seconds": 3600 if best["interval"]=="1h" else 14400 if best["interval"]=="4h" else 86400, "base_capital": base_capital}, "metrics": best["metrics"]}