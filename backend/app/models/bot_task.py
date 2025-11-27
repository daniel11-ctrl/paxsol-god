from sqlalchemy import Column, String, DateTime, JSON, Boolean
from datetime import datetime
import uuid
from app.models.database import Base


class BotTask(Base):
    __tablename__ = "bot_tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), index=True, nullable=False)
    config = Column(JSON, default={})
    running = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)