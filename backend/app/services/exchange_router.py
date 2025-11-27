from typing import Optional
from sqlalchemy.orm import Session
from app.models.user_settings import UserSettings


class ExchangeRouter:
    def __init__(self, db: Session):
        self.db = db

    def place_order(self, user_id: str, symbol: str, side: str, quantity: float, mode_hint: Optional[str] = None) -> dict:
        us: Optional[UserSettings] = self.db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
        mode = mode_hint
        ex = (us.exchange_integrations if us else {}) or {}
        binance = ex.get("binance") or {}
        mode = mode or binance.get("mode") or "paper"
        enabled = bool(binance.get("enabled"))
        if not enabled or mode == "paper":
            return {"status": "paper", "symbol": symbol, "side": side, "quantity": quantity}
        # Live mode stub (extend with real API client)
        api_key = binance.get("api_key")
        api_secret = binance.get("api_secret")
        if not api_key or not api_secret:
            return {"status": "error", "error": "Missing API credentials", "symbol": symbol}
        # TODO: integrate real exchange SDK here
        return {"status": "live_stub", "symbol": symbol, "side": side, "quantity": quantity}