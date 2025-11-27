"""
Binance WebSocket Manager for Real-Time Price Streaming
"""
import asyncio
import json
import logging
from typing import Dict, Callable, List, Optional
from datetime import datetime
import websockets
from threading import Thread, Lock

logger = logging.getLogger(__name__)

class BinanceWebSocketManager:
    """
    Manages WebSocket connections to Binance for real-time price updates.
    """
    
    def __init__(self):
        self.base_url = "wss://stream.binance.com:9443/ws"
        self.subscriptions: Dict[str, websockets.WebSocketClientProtocol] = {}
        self.latest_prices: Dict[str, float] = {}
        self.callbacks: List[Callable] = []
        self.lock = Lock()
        self.running = False
        
    async def subscribe_to_ticker(self, symbol: str):
        """
        Subscribe to ticker stream for a symbol.
        
        Args:
            symbol: Trading pair (e.g., "btcusdt")
        """
        stream_name = f"{symbol.lower()}@ticker"
        url = f"{self.base_url}/{stream_name}"
        
        try:
            async with websockets.connect(url) as websocket:
                logger.info(f"Connected to {stream_name}")
                self.subscriptions[symbol] = websocket
                
                async for message in websocket:
                    data = json.loads(message)
                    
                    # Extract current price
                    if 'c' in data:  # 'c' is current price in ticker stream
                        price = float(data['c'])
                        
                        with self.lock:
                            self.latest_prices[symbol.upper()] = price
                        
                        # Trigger callbacks
                        for callback in self.callbacks:
                            try:
                                callback(symbol.upper(), price)
                            except Exception as e:
                                logger.error(f"Callback error: {e}")
                                
        except Exception as e:
            logger.error(f"WebSocket error for {symbol}: {e}")
            # Attempt reconnection after 5 seconds
            await asyncio.sleep(5)
            if self.running:
                await self.subscribe_to_ticker(symbol)
    
    async def subscribe_to_multiple(self, symbols: List[str]):
        """
        Subscribe to multiple symbol streams simultaneously.
        
        Args:
            symbols: List of trading pairs
        """
        self.running = True
        tasks = [self.subscribe_to_ticker(symbol) for symbol in symbols]
        await asyncio.gather(*tasks, return_exceptions=True)
    
    def start(self, symbols: List[str]):
        """
        Start WebSocket connections in a background thread.
        
        Args:
            symbols: List of trading pairs to subscribe to
        """
        def run_async():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.subscribe_to_multiple(symbols))
        
        thread = Thread(target=run_async, daemon=True)
        thread.start()
        logger.info(f"Started WebSocket for {len(symbols)} symbols")
    
    def stop(self):
        """Stop all WebSocket connections."""
        self.running = False
        self.subscriptions.clear()
        logger.info("Stopped all WebSocket connections")
    
    def get_latest_price(self, symbol: str) -> Optional[float]:
        """
        Get the latest cached price for a symbol.
        
        Args:
            symbol: Trading pair (e.g., "BTCUSDT")
            
        Returns:
            Latest price or None if not available
        """
        with self.lock:
            return self.latest_prices.get(symbol.upper())
    
    def get_all_prices(self) -> Dict[str, float]:
        """Get all latest prices."""
        with self.lock:
            return self.latest_prices.copy()
    
    def on_price_update(self, callback: Callable[[str, float], None]):
        """
        Register a callback for price updates.
        
        Args:
            callback: Function to call on price update (symbol, price)
        """
        self.callbacks.append(callback)
    
    def remove_callback(self, callback: Callable):
        """Remove a registered callback."""
        if callback in self.callbacks:
            self.callbacks.remove(callback)


# Global instance
_ws_manager = None

def get_websocket_manager() -> BinanceWebSocketManager:
    """Get or create the global WebSocket manager instance."""
    global _ws_manager
    if _ws_manager is None:
        _ws_manager = BinanceWebSocketManager()
    return _ws_manager
