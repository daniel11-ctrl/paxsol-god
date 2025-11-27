from fastapi import FastAPI
from fastapi import WebSocket
from app.ws import register, unregister
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import signals, auth, trading, backtest, sentiment, pairs, pairs_trading, bot_manager, sample_data
from app.api.v1 import settings as settings_api
from app.config import settings
from app.models.database import Base, engine, SessionLocal
from app.models.user import User
from app.models.user_settings import UserSettings
from app.models.bot_task import BotTask
from app.models.signal import Signal
from app.services.auth_service import AuthService
from app.services.signal_service import SignalService

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Crypto Signals SaaS Platform API"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(signals.router, prefix="/api/v1/signals", tags=["signals"]) 
app.include_router(trading.router, prefix="/api/v1/trading", tags=["trading"]) 
app.include_router(backtest.router, prefix="/api/v1/backtest", tags=["backtest"]) 
app.include_router(settings_api.router, prefix="/api/v1/settings", tags=["settings"]) 
app.include_router(sentiment.router, prefix="/api/v1/sentiment", tags=["sentiment"]) 
app.include_router(pairs.router, prefix="/api/v1/pairs", tags=["pairs"])
app.include_router(pairs_trading.router, prefix="/api/v1/trading", tags=["pairs_trading"])
app.include_router(bot_manager.router, prefix="/api/v1/bot", tags=["bot_manager"])
app.include_router(sample_data.router, prefix="/api/v1/samples", tags=["sample_data"])


@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)
    if settings.SANDBOX:
        db = SessionLocal()
        try:
            if not db.query(User).filter(User.email == "test@example.com").first():
                AuthService.create_user(db, "test@example.com", "test123456")
            if db.query(Signal).count() == 0:
                service = SignalService(db)
                for s in ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "ADAUSDT"]:
                    try:
                        service.generate_and_save_signal(s)
                    except Exception:
                        pass
        finally:
            db.close()
    # Rehydrate bot tasks
    db = SessionLocal()
    try:
        tasks = db.query(BotTask).filter(BotTask.running == True).all()
        for bt in tasks:
            import asyncio
            from app.api.v1.trading import _bot_loop, _bot_tasks, _bot_configs
            cfg = bt.config or {}
            _bot_configs[bt.user_id] = cfg
            t = asyncio.create_task(_bot_loop(bt.user_id, cfg))
            _bot_tasks[bt.user_id] = t
    finally:
        db.close()

@app.get("/")
async def root():
    return {
        "message": "Crypto Signals API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await register(ws)
    try:
        while True:
            await ws.receive_text()
    except Exception:
        await unregister(ws)

