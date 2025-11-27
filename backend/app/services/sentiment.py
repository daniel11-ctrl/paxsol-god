from typing import Optional
from sqlalchemy.orm import Session
from app.models.user_settings import UserSettings


class SentimentService:
    def __init__(self, db: Optional[Session] = None):
        self.db = db

    def get_score(self, symbol: str) -> float:
        if not self.db:
            return 50.0
        us: Optional[UserSettings] = self.db.query(UserSettings).first()
        intel = (us.intel_integrations if us else {}) or {}
        lunar = intel.get("lunarcrush") or {}
        sant = intel.get("santiment") or {}
        glass = intel.get("glassnode") or {}
        enabled = any([(lunar.get("enabled")), (sant.get("enabled")), (glass.get("enabled"))])
        if not enabled:
            return 50.0
        return 50.0