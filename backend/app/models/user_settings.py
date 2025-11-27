from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON
from datetime import datetime
import uuid
from app.models.database import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    intel_integrations = Column(SQLiteJSON, default={})
    exchange_integrations = Column(SQLiteJSON, default={})
    preferences = Column(SQLiteJSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "intel_integrations": self.intel_integrations or {},
            "exchange_integrations": self.exchange_integrations or {},
            "preferences": self.preferences or {},
        }