from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from app.services.backtest_service import BacktestService


router = APIRouter()


class BacktestRequest(BaseModel):
    symbol: str
    strategy: Optional[str] = "momentum"
    interval: Optional[str] = "1h"
    window: Optional[int] = 500


@router.post("/run")
async def run_backtest(req: BacktestRequest):
    svc = BacktestService()
    metrics = svc.run(req.symbol, strategy=req.strategy or "momentum", interval=req.interval or "1h", window=req.window or 500)
    return {"symbol": req.symbol.upper(), "strategy": req.strategy, "interval": req.interval, "metrics": metrics}


@router.post("/optimize")
async def optimize_symbol(req: BacktestRequest):
    svc = BacktestService()
    result = svc.optimize(req.symbol)
    return result