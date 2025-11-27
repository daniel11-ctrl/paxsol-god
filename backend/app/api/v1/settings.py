from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict, Any
from app.models.database import get_db
from app.api.v1.auth import get_current_user
from app.models.user import User
from app.models.user_settings import UserSettings

router = APIRouter()


class SettingsPayload(BaseModel):
    intel_integrations: Optional[Dict[str, Any]] = None
    exchange_integrations: Optional[Dict[str, Any]] = None
    preferences: Optional[Dict[str, Any]] = None


@router.get("/")
async def get_settings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    s = db.query(UserSettings).filter(UserSettings.user_id == str(current_user.id)).first()
    if not s:
        s = UserSettings(user_id=str(current_user.id))
        db.add(s)
        db.commit()
        db.refresh(s)
    return s.to_dict()


@router.post("/")
async def update_settings(payload: SettingsPayload, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    s = db.query(UserSettings).filter(UserSettings.user_id == str(current_user.id)).first()
    if not s:
        s = UserSettings(user_id=str(current_user.id))
        db.add(s)
    if payload.intel_integrations is not None:
        s.intel_integrations = payload.intel_integrations
    if payload.exchange_integrations is not None:
        s.exchange_integrations = payload.exchange_integrations
    if payload.preferences is not None:
        s.preferences = payload.preferences
    db.commit()
    db.refresh(s)
    return s.to_dict()