from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from app.models.database import get_db
from app.signal_generator.strategies.pairs_trading import PairsTradingStrategy
from app.signal_generator.market_data import MarketDataAggregator
from app.services.binance_websocket import get_websocket_manager
import logging
import json
import asyncio

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize strategy and market data
pairs_strategy = PairsTradingStrategy()
market_data = MarketDataAggregator()

# Top symbols for pairs trading
TOP_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT",
    "ADAUSDT", "DOGEUSDT", "MATICUSDT", "DOTUSDT",
    "AVAXUSDT", "LINKUSDT"
]

@router.get("/scan", response_model=Dict)
async def scan_for_pairs(
    timeframe: str = "1h",
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Scan for cointegrated pairs among top assets.
    """
    try:
        # Fetch real market data for top symbols
        prices_data = {}
        
        for symbol in TOP_SYMBOLS:
            df = await market_data.get_historical_data(symbol, timeframe, limit=200)
            if df is not None and not df.empty:
                prices_data[symbol] = df['close']
        
        if len(prices_data) < 2:
            return {
                "status": "error",
                "message": "Insufficient data for pairs scanning"
            }
        
        import pandas as pd
        prices_df = pd.DataFrame(prices_data)
        
        # Run Cointegration Scan
        pairs = pairs_strategy.find_cointegrated_pairs(prices_df)
        
        # Format results
        results = []
        for p in pairs:
            results.append({
                "symbol_a": p[0],
                "symbol_b": p[1],
                "p_value": float(p[2]),
                "beta": float(p[3])
            })
            
        return {
            "status": "success",
            "pairs_found": len(results),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error scanning for pairs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analyze/{symbol_a}/{symbol_b}", response_model=Dict)
async def analyze_pair(
    symbol_a: str,
    symbol_b: str,
    timeframe: str = "1h",
    db: Session = Depends(get_db)
):
    """
    Analyze a specific pair for trading signals using real market data.
    """
    try:
        # Fetch real market data
        df_a = await market_data.get_historical_data(symbol_a, timeframe, limit=200)
        df_b = await market_data.get_historical_data(symbol_b, timeframe, limit=200)
        
        if df_a is None or df_b is None:
            raise HTTPException(status_code=404, detail="Market data not found")
        
        if df_a.empty or df_b.empty:
            raise HTTPException(status_code=404, detail="No market data available")
            
        # Analyze the pair
        result = pairs_strategy.analyze_pair(symbol_a, symbol_b, df_a['close'], df_b['close'])
        
        if result.get("status") == "error":
            raise HTTPException(status_code=500, detail=result.get("message", "Analysis failed"))
        
        if result.get("status") == "insufficient_data":
            raise HTTPException(status_code=400, detail="Insufficient historical data for analysis")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing pair {symbol_a}-{symbol_b}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.websocket("/ws/{symbol_a}/{symbol_b}")
async def websocket_pair_stream(
    websocket: WebSocket,
    symbol_a: str,
    symbol_b: str
):
    """
    WebSocket endpoint for real-time pair analysis updates.
    Streams Z-scores and signals as prices update.
    """
    await websocket.accept()
    
    try:
        # Get WebSocket manager
        ws_manager = get_websocket_manager()
        
        # Start WebSocket for both symbols if not already started
        symbols = [symbol_a, symbol_b]
        ws_manager.start(symbols)
        
        # Fetch initial historical data
        df_a = await market_data.get_historical_data(symbol_a, "1h", limit=200)
        df_b = await market_data.get_historical_data(symbol_b, "1h", limit=200)
        
        if df_a is None or df_b is None or df_a.empty or df_b.empty:
            await websocket.send_json({"error": "Market data not available"})
            await websocket.close()
            return
        
        # Send initial analysis
        result = pairs_strategy.analyze_pair(symbol_a, symbol_b, df_a['close'], df_b['close'])
        await websocket.send_json(result)
        
        # Stream updates every 2 seconds
        while True:
            try:
                # Get latest prices from WebSocket
                price_a = ws_manager.get_latest_price(symbol_a)
                price_b = ws_manager.get_latest_price(symbol_b)
                
                if price_a and price_b:
                    # Update price series with latest values
                    import pandas as pd
                    updated_a = pd.concat([df_a['close'][1:], pd.Series([price_a])])
                    updated_b = pd.concat([df_b['close'][1:], pd.Series([price_b])])
                    
                    # Re-analyze with updated prices
                    result = pairs_strategy.analyze_pair(symbol_a, symbol_b, updated_a, updated_b)
                    
                    # Send update
                    await websocket.send_json(result)
                
                # Wait before next update
                await asyncio.sleep(2)
                
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected for {symbol_a}-{symbol_b}")
                break
            except Exception as e:
                logger.error(f"Error in WebSocket stream: {e}")
                await websocket.send_json({"error": str(e)})
                break
                
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        try:
            await websocket.close()
        except:
            pass

@router.get("/live/{symbol_a}/{symbol_b}", response_model=Dict)
async def get_live_spread(
    symbol_a: str,
    symbol_b: str,
    db: Session = Depends(get_db)
):
    """
    Get current spread and Z-score for a pair (for live monitoring).
    """
    try:
        # Get current prices
        price_a = await market_data.get_current_price(symbol_a)
        price_b = await market_data.get_current_price(symbol_b)
        
        if price_a is None or price_b is None:
            raise HTTPException(status_code=404, detail="Current price not available")
        
        # Get historical data for Z-score calculation
        df_a = await market_data.get_historical_data(symbol_a, "1h", limit=200)
        df_b = await market_data.get_historical_data(symbol_b, "1h", limit=200)
        
        if df_a is None or df_b is None or df_a.empty or df_b.empty:
            raise HTTPException(status_code=404, detail="Historical data not available")
        
        # Analyze to get Z-score
        analysis = pairs_strategy.analyze_pair(symbol_a, symbol_b, df_a['close'], df_b['close'])
        
        return {
            "pair": f"{symbol_a}-{symbol_b}",
            "price_a": price_a,
            "price_b": price_b,
            "z_score": analysis.get("z_score"),
            "signal": analysis.get("signal"),
            "beta": analysis.get("beta"),
            "timestamp": analysis.get("timestamp")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting live spread for {symbol_a}-{symbol_b}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
