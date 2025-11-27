from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import asyncio
from typing import Dict
from app.models.database import SessionLocal
from app.services.signal_service import SignalService
from sqlalchemy.orm import Session
from decimal import Decimal
from typing import Optional, List
from app.models.database import get_db
from app.models.signal import Signal
from app.models.position import Position, PositionStatus
from app.models.bot_task import BotTask
from datetime import datetime, timedelta
from app.api.v1.auth import get_current_user
from app.signal_generator.data_collectors.price_collector import PriceCollector
from app.config import settings
from app.services.exchange_router import ExchangeRouter
from app.ws import broadcast
from app.models.user_settings import UserSettings

router = APIRouter()


@router.get("/positions")
async def list_positions(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    items = db.query(Position).filter(Position.user_id == str(current_user.id)).order_by(Position.created_at.desc()).all()
    def serialize(p: Position):
        return {
            "id": str(p.id),
            "symbol": p.symbol,
            "entry_price": float(p.entry_price),
            "quantity": float(p.quantity),
            "stop_loss": float(p.stop_loss) if p.stop_loss else None,
            "take_profit": float(p.take_profit) if p.take_profit else None,
            "status": p.status.value,
            "pnl": float(p.pnl) if p.pnl else 0.0,
            "created_at": p.created_at.isoformat(),
            "closed_at": p.closed_at.isoformat() if p.closed_at else None,
            "signal_id": p.signal_id,
        }
    return [serialize(p) for p in items]


@router.post("/open_from_signal/{signal_id}")
async def open_from_signal(
    signal_id: str,
    quantity: Optional[float] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    sig: Optional[Signal] = db.query(Signal).filter(Signal.id == signal_id).first()
    if not sig:
        raise HTTPException(status_code=404, detail="Signal not found")
    entry = float(sig.entry_price) if sig.entry_price else None
    if entry is None:
        raise HTTPException(status_code=400, detail="Signal missing entry price")
    base_capital = 1000.0
    kelly = float(sig.kelly_fraction or 0.0)
    position_value = base_capital * max(0.0, min(0.3, kelly)) if quantity is None else quantity * entry
    qty = position_value / entry
    router = ExchangeRouter(db)
    _ = router.place_order(str(current_user.id), sig.symbol, 'BUY' if sig.signal_type == 'BUY' else 'SELL', qty)
    p = Position(
        user_id=str(current_user.id),
        signal_id=str(sig.id),
        symbol=sig.symbol,
        entry_price=Decimal(str(entry)),
        quantity=Decimal(str(qty)),
        stop_loss=Decimal(str(sig.stop_loss)) if sig.stop_loss else None,
        status=PositionStatus.OPEN,
    )
    tp1 = None
    if sig.take_profit and isinstance(sig.take_profit, list) and len(sig.take_profit) > 0:
        tp1 = sig.take_profit[0].get("price")
    if tp1:
        p.take_profit = Decimal(str(tp1))
    db.add(p)
    db.commit()
    db.refresh(p)
    try:
        import asyncio
        asyncio.create_task(broadcast({"type": "position_open", "symbol": p.symbol, "id": str(p.id)}))
    except Exception:
        pass
    return {
        "id": str(p.id),
        "symbol": p.symbol,
        "quantity": float(p.quantity),
        "entry_price": float(p.entry_price),
        "stop_loss": float(p.stop_loss) if p.stop_loss else None,
        "take_profit": float(p.take_profit) if p.take_profit else None,
        "status": p.status.value,
    }


@router.post("/close/{position_id}")
async def close_position(
    position_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    p: Optional[Position] = db.query(Position).filter(Position.id == position_id, Position.user_id == str(current_user.id)).first()
    if not p:
        raise HTTPException(status_code=404, detail="Position not found")
    if p.status == PositionStatus.CLOSED:
        return {"id": str(p.id), "status": p.status.value}
    collector = PriceCollector(api_key=settings.BINANCE_API_KEY, api_secret=settings.BINANCE_API_SECRET)
    price = collector.get_current_price(p.symbol)
    if price is None:
        raise HTTPException(status_code=400, detail="No current price")
    pnl = (Decimal(str(price)) - p.entry_price) * p.quantity
    p.pnl = pnl
    p.status = PositionStatus.CLOSED
    from datetime import datetime
    p.closed_at = datetime.utcnow()
    db.add(p)
    db.commit()
    db.refresh(p)
    try:
        import asyncio
        asyncio.create_task(broadcast({"type": "position_close", "symbol": p.symbol, "id": str(p.id)}))
    except Exception:
        pass
    return {
        "id": str(p.id),
        "status": p.status.value,
        "pnl": float(p.pnl) if p.pnl else 0.0,
        "closed_at": p.closed_at.isoformat() if p.closed_at else None,
    }
_bot_tasks: Dict[str, asyncio.Task] = {}
_bot_configs: Dict[str, dict] = {}

async def _bot_loop(user_id: str, config: dict):
    interval = int(config.get("interval_seconds", 60))
    symbols = config.get("symbols", ["BTCUSDT"])
    strategy = config.get("strategy", "ml")
    auto_trade = bool(config.get("auto_trade", True))
    while True:
        for sym in symbols:
            db = SessionLocal()
            try:
                prefs = {}
                us = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
                if us and isinstance(us.preferences, dict):
                    prefs = us.preferences
                if prefs.get("trading_enabled") is False:
                    continue
                if prefs.get("default_strategy"):
                    strategy = prefs.get("default_strategy")
                service = SignalService(db)
                sig = service.generate_and_save_signal(sym, strategy=strategy)
                if auto_trade and sig:
                    entry = float(sig.entry_price) if sig.entry_price else None
                    if entry:
                        min_conf = float(prefs.get("min_confidence", 0))
                        w = float(prefs.get("sentiment_weight", 0) or 0) / 100.0
                        eff_conf = float(sig.confidence or 0)
                        if w > 0:
                            df = service.price_collector.get_klines(sym, interval="1h", limit=50)
                            sent = 50.0
                            if not df.empty:
                                r = df["close"].pct_change().fillna(0.0)
                                m = float(r.tail(20).mean())
                                sent = max(0.0, min(100.0, 50.0 + (m * 1000.0)))
                            eff_conf = eff_conf * (1.0 - w) + sent * w
                        if min_conf and eff_conf < min_conf:
                            continue
                        max_pos = int(prefs.get("risk", {}).get("max_positions", 0))
                        if max_pos > 0:
                            open_count = db.query(Position).filter(Position.user_id == user_id, Position.status == PositionStatus.OPEN).count()
                            if open_count >= max_pos:
                                continue
                        base_capital = float(config.get("base_capital", 1000.0))
                        kelly = float(sig.kelly_fraction or 0.0)
                        position_value = base_capital * max(0.0, min(0.3, kelly))
                        qty = position_value / entry
                        router = ExchangeRouter(db)
                        _ = router.place_order(user_id, sig.symbol, 'BUY' if sig.signal_type == 'BUY' else 'SELL', float(qty))
                        p = Position(
                            user_id=user_id,
                            signal_id=str(sig.id),
                            symbol=sig.symbol,
                            entry_price=Decimal(str(entry)),
                            quantity=Decimal(str(qty)),
                            stop_loss=Decimal(str(sig.stop_loss)) if sig.stop_loss else None,
                            status=PositionStatus.OPEN,
                        )
                        tp1 = None
                        if sig.take_profit and isinstance(sig.take_profit, list) and len(sig.take_profit) > 0:
                            tp1 = sig.take_profit[0].get("price")
                        if tp1:
                            p.take_profit = Decimal(str(tp1))
                        db.add(p)
                        db.commit()
                
            finally:
                db.close()
        # manage exits and trailing stops
        dbm = SessionLocal()
        try:
            us = dbm.query(UserSettings).filter(UserSettings.user_id == user_id).first()
            prefs = us.preferences if (us and isinstance(us.preferences, dict)) else {}
            trailing_pct = float(prefs.get("risk", {}).get("trailing_stop_pct", 0) or 0)
            collector = PriceCollector(api_key=settings.BINANCE_API_KEY, api_secret=settings.BINANCE_API_SECRET)
            open_positions = dbm.query(Position).filter(Position.user_id == user_id, Position.status == PositionStatus.OPEN).all()
            for p in open_positions:
                price = collector.get_current_price(p.symbol)
                if price is None:
                    continue
                # take profit
                if p.take_profit and float(price) >= float(p.take_profit):
                    pnl = (Decimal(str(price)) - p.entry_price) * p.quantity
                    p.pnl = pnl
                    p.status = PositionStatus.CLOSED
                    from datetime import datetime
                    p.closed_at = datetime.utcnow()
                    dbm.add(p)
                    dbm.commit()
                    continue
                # stop loss or trailing stop update
                if trailing_pct and float(price) > float(p.entry_price):
                    new_stop = float(price) * (1.0 - trailing_pct)
                    if not p.stop_loss or new_stop > float(p.stop_loss):
                        p.stop_loss = Decimal(str(new_stop))
                if p.stop_loss and float(price) <= float(p.stop_loss):
                    pnl = (Decimal(str(price)) - p.entry_price) * p.quantity
                    p.pnl = pnl
                    p.status = PositionStatus.CLOSED
                    from datetime import datetime
                    p.closed_at = datetime.utcnow()
                    dbm.add(p)
                    dbm.commit()
            
            # guardrails: max consecutive losses and auto pause daily loss
            risk = prefs.get("risk", {}) if isinstance(prefs.get("risk", {}), dict) else {}
            max_losses = int(risk.get("max_consecutive_losses", 0) or 0)
            auto_pause_pct = float(risk.get("auto_pause_loss_pct", 0) or 0)
            breached = False
            if max_losses > 0:
                recent = dbm.query(Position).filter(Position.user_id == user_id, Position.status == PositionStatus.CLOSED).order_by(Position.closed_at.desc()).limit(max_losses).all()
                if len(recent) >= max_losses and all(float(p.pnl or 0) <= 0 for p in recent):
                    breached = True
            if auto_pause_pct > 0:
                since = datetime.utcnow() - timedelta(hours=24)
                day = dbm.query(Position).filter(Position.user_id == user_id, Position.status == PositionStatus.CLOSED, Position.closed_at >= since).all()
                total_pnl = sum(float(p.pnl or 0) for p in day)
                base_capital = float(_bot_configs.get(user_id, {}).get("base_capital", 1000.0))
                if base_capital > 0 and (total_pnl / base_capital) * 100 <= -auto_pause_pct:
                    breached = True
            if breached:
                if us:
                    prefs["trading_enabled"] = False
                    us.preferences = prefs
                    dbm.add(us)
                    dbm.commit()

        finally:
            dbm.close()
        await asyncio.sleep(interval)

class BotStartRequest(BaseModel):
    symbols: Optional[List[str]] = None
    strategy: str = "ml"
    interval_seconds: int = 60
    auto_trade: bool = True
    base_capital: Optional[float] = None


@router.post("/bot/start")
async def start_bot(
    req: BotStartRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    uid = str(current_user.id)
    if uid in _bot_tasks:
        _bot_tasks[uid].cancel()
    cfg = {
        "symbols": (req.symbols or ["BTCUSDT"]),
        "strategy": req.strategy,
        "interval_seconds": req.interval_seconds,
        "auto_trade": req.auto_trade,
        "base_capital": req.base_capital if req.base_capital is not None else 1000.0,
    }
    _bot_configs[uid] = cfg
    task = asyncio.create_task(_bot_loop(uid, cfg))
    _bot_tasks[uid] = task
    bt = db.query(BotTask).filter(BotTask.user_id == uid).first()
    if not bt:
        bt = BotTask(user_id=uid, config=cfg, running=True)
        db.add(bt)
    else:
        bt.config = cfg
        bt.running = True
        db.add(bt)
    db.commit()
    return {"status": "running", "config": cfg}

@router.post("/bot/stop")
async def stop_bot(current_user=Depends(get_current_user)):
    uid = str(current_user.id)
    task = _bot_tasks.get(uid)
    if task:
        task.cancel()
        _bot_tasks.pop(uid, None)
    bt = db.query(BotTask).filter(BotTask.user_id == uid).first()
    if bt:
        bt.running = False
        db.add(bt)
        db.commit()
    return {"status": "stopped"}

@router.get("/bot/status")
async def bot_status(current_user=Depends(get_current_user)):
    uid = str(current_user.id)
    running = uid in _bot_tasks and not _bot_tasks[uid].done()
    bt = db.query(BotTask).filter(BotTask.user_id == uid).first()
    cfg = _bot_configs.get(uid) or (bt.config if bt else None)
    return {"running": running or (bt.running if bt else False), "config": cfg}