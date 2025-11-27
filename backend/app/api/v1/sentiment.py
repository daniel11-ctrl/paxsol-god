from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.api.v1.auth import get_current_user
from app.models.user_settings import UserSettings
from app.signal_generator.data_collectors.sentiment_collector import SentimentCollector

router = APIRouter()


@router.get("/{symbol}")
async def get_sentiment(
    symbol: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get combined sentiment data for a symbol from all configured sources.
    
    Args:
        symbol: Crypto symbol (e.g., "BTC", "ETH", "BTCUSDT")
    
    Returns:
        Combined sentiment data from LunarCrush, Santiment, and Glassnode
    """
    # Get user settings for API keys
    us = db.query(UserSettings).filter(
        UserSettings.user_id == str(current_user.id)
    ).first()
    
    if not us:
        raise HTTPException(status_code=404, detail="User settings not found")
    
    intel = us.intel_integrations or {}
    
    # Extract API keys
    lunarcrush = intel.get("lunarcrush", {})
    santiment = intel.get("santiment", {})
    glassnode = intel.get("glassnode", {})
    
    lunarcrush_key = lunarcrush.get("api_key") if lunarcrush.get("enabled") else None
    santiment_key = santiment.get("api_key") if santiment.get("enabled") else None
    glassnode_key = glassnode.get("api_key") if glassnode.get("enabled") else None
    
    # Initialize collector
    collector = SentimentCollector(
        lunarcrush_key=lunarcrush_key,
        santiment_key=santiment_key,
        glassnode_key=glassnode_key
    )
    
    # Clean symbol (remove USDT suffix if present)
    clean_symbol = symbol.replace("USDT", "").replace("USD", "")
    
    # Get combined sentiment
    sentiment_data = collector.get_combined_sentiment(clean_symbol)
    
    return sentiment_data


@router.get("/{symbol}/lunarcrush")
async def get_lunarcrush_sentiment(
    symbol: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get LunarCrush sentiment data only."""
    us = db.query(UserSettings).filter(
        UserSettings.user_id == str(current_user.id)
    ).first()
    
    if not us:
        raise HTTPException(status_code=404, detail="User settings not found")
    
    intel = us.intel_integrations or {}
    lunarcrush = intel.get("lunarcrush", {})
    
    if not lunarcrush.get("enabled"):
        raise HTTPException(status_code=400, detail="LunarCrush not enabled")
    
    api_key = lunarcrush.get("api_key")
    if not api_key:
        raise HTTPException(status_code=400, detail="LunarCrush API key not configured")
    
    collector = SentimentCollector(lunarcrush_key=api_key)
    clean_symbol = symbol.replace("USDT", "").replace("USD", "")
    
    data = collector.get_lunarcrush_sentiment(clean_symbol)
    
    if data is None:
        raise HTTPException(status_code=404, detail="Sentiment data not available")
    
    return data


@router.get("/{symbol}/santiment")
async def get_santiment_metrics(
    symbol: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get Santiment on-chain metrics only."""
    us = db.query(UserSettings).filter(
        UserSettings.user_id == str(current_user.id)
    ).first()
    
    if not us:
        raise HTTPException(status_code=404, detail="User settings not found")
    
    intel = us.intel_integrations or {}
    santiment = intel.get("santiment", {})
    
    if not santiment.get("enabled"):
        raise HTTPException(status_code=400, detail="Santiment not enabled")
    
    api_key = santiment.get("api_key")
    if not api_key:
        raise HTTPException(status_code=400, detail="Santiment API key not configured")
    
    collector = SentimentCollector(santiment_key=api_key)
    clean_symbol = symbol.replace("USDT", "").replace("USD", "")
    
    data = collector.get_santiment_metrics(clean_symbol)
    
    if data is None:
        raise HTTPException(status_code=404, detail="Metrics not available")
    
    return data


@router.get("/{symbol}/glassnode")
async def get_glassnode_data(
    symbol: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get Glassnode blockchain data only."""
    us = db.query(UserSettings).filter(
        UserSettings.user_id == str(current_user.id)
    ).first()
    
    if not us:
        raise HTTPException(status_code=404, detail="User settings not found")
    
    intel = us.intel_integrations or {}
    glassnode = intel.get("glassnode", {})
    
    if not glassnode.get("enabled"):
        raise HTTPException(status_code=400, detail="Glassnode not enabled")
    
    api_key = glassnode.get("api_key")
    if not api_key:
        raise HTTPException(status_code=400, detail="Glassnode API key not configured")
    
    collector = SentimentCollector(glassnode_key=api_key)
    clean_symbol = symbol.replace("USDT", "").replace("USD", "")
    
    data = collector.get_glassnode_data(clean_symbol)
    
    if data is None:
        raise HTTPException(status_code=404, detail="Data not available")
    
    return data
