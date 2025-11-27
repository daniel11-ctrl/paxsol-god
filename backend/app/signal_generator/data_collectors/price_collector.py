import pandas as pd
from binance.client import Client
from typing import List, Optional, Dict
import time


class PriceCollector:
    """Collects price data from Binance API"""
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        self.client = Client(api_key=api_key, api_secret=api_secret)
    
    def get_klines(self, symbol: str, interval: str = "1h", limit: int = 200) -> pd.DataFrame:
        """
        Get candlestick data from Binance
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            interval: Kline interval (1m, 5m, 15m, 1h, 4h, 1d)
            limit: Number of klines to retrieve (max 1000)
        
        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume
        """
        try:
            klines = self.client.get_klines(symbol=symbol, interval=interval, limit=limit)
            
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # Convert to proper types
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            # Keep only needed columns
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            df.set_index('timestamp', inplace=True)
            
            return df
            
        except Exception as e:
            print(f"Error fetching klines for {symbol}: {e}")
            return pd.DataFrame()
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            print(f"Error fetching price for {symbol}: {e}")
            return None
    
    def get_order_book(self, symbol: str, limit: int = 20) -> Dict[str, List[List[float]]]:
        """
        Fetch current order book depth for a symbol.

        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            limit: Number of levels to fetch for bids and asks (max 100 on Binance)

        Returns:
            Dictionary with bids and asks as lists of [price, quantity]
        """
        try:
            order_book = self.client.get_order_book(symbol=symbol, limit=limit)
            bids = [[float(price), float(qty)] for price, qty in order_book.get("bids", [])]
            asks = [[float(price), float(qty)] for price, qty in order_book.get("asks", [])]
            return {"bids": bids, "asks": asks}
        except Exception as e:
            print(f"Error fetching order book for {symbol}: {e}")
            return {"bids": [], "asks": []}
    
    def get_24h_stats(self, symbol: str) -> dict:
        """Get 24h statistics for a symbol"""
        try:
            stats = self.client.get_ticker(symbol=symbol)
            return {
                'price': float(stats['lastPrice']),
                'price_change': float(stats['priceChangePercent']),
                'volume': float(stats['volume']),
                'high': float(stats['highPrice']),
                'low': float(stats['lowPrice'])
            }
        except Exception as e:
            print(f"Error fetching 24h stats for {symbol}: {e}")
            return {}

