"""
External data collectors for market intelligence.

Integrates with:
- LunarCrush: Social sentiment and engagement metrics
- Santiment: On-chain metrics and network activity
- Glassnode: Blockchain data and holder behavior
"""

import requests
import logging
from typing import Optional, Dict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SentimentCollector:
    """
    Collects sentiment and market intelligence data from external sources.
    """
    
    def __init__(
        self,
        lunarcrush_key: Optional[str] = None,
        santiment_key: Optional[str] = None,
        glassnode_key: Optional[str] = None
    ):
        self.lunarcrush_key = lunarcrush_key
        self.santiment_key = santiment_key
        self.glassnode_key = glassnode_key
    
    def get_lunarcrush_sentiment(self, symbol: str) -> Optional[Dict]:
        """
        Get social sentiment from LunarCrush API v4.
        
        Args:
            symbol: Crypto symbol (e.g., "BTC", "ETH")
        
        Returns:
            {
                "sentiment_score": float (0-100),
                "social_volume": int,
                "galaxy_score": float (0-100),
                "alt_rank": int,
                "sentiment": str ("bullish"/"bearish"/"neutral")
            }
        """
        if not self.lunarcrush_key:
            logger.warning("LunarCrush API key not configured")
            return None
        
        try:
            # LunarCrush API v4 (new endpoint)
            url = "https://lunarcrush.com/api4/public/coins/list/v2"
            headers = {
                "Authorization": f"Bearer {self.lunarcrush_key}"
            }
            params = {
                "symbol": symbol
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            # Handle 402 Payment Required (Free tier limits or paid-only endpoint)
            if response.status_code == 402:
                logger.warning("LunarCrush API: Payment required for this endpoint")
                return {
                    "sentiment_score": 50.0,
                    "social_volume": 0,
                    "galaxy_score": 50.0,
                    "alt_rank": 0,
                    "sentiment": "neutral",
                    "source": "lunarcrush",
                    "status": "payment_required",
                    "note": "LunarCrush v4 requires a paid plan for this data"
                }
                
            response.raise_for_status()
            
            data = response.json()
            
            # Check if we got data
            if data.get("data") and len(data["data"]) > 0:
                asset = data["data"][0]
                
                # Extract sentiment metrics from v4 API
                # Note: v4 structure might be different, adjust as needed
                sentiment_score = float(asset.get("sentiment", asset.get("social_score", 50)))
                social_volume = int(asset.get("social_volume", asset.get("social_mentions", 0)))
                galaxy_score = float(asset.get("galaxy_score", asset.get("alt_rank_score", 50)))
                alt_rank = int(asset.get("alt_rank", asset.get("rank", 0)))
                
                # Determine sentiment direction
                if sentiment_score > 60:
                    sentiment = "bullish"
                elif sentiment_score < 40:
                    sentiment = "bearish"
                else:
                    sentiment = "neutral"
                
                return {
                    "sentiment_score": sentiment_score,
                    "social_volume": social_volume,
                    "galaxy_score": galaxy_score,
                    "alt_rank": alt_rank,
                    "sentiment": sentiment,
                    "source": "lunarcrush",
                    "status": "connected"
                }
            
            return None
        
        except requests.exceptions.RequestException as e:
            logger.error(f"LunarCrush API error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing LunarCrush data: {e}")
            return None
    
    def get_santiment_metrics(self, symbol: str) -> Optional[Dict]:
        """
        Get on-chain metrics from Santiment (optimized for free tier).
        
        Args:
            symbol: Crypto symbol (e.g., "BTC", "ETH")
        
        Returns:
            {
                "price_usd": float,
                "volume_usd": float,
                "market_cap_usd": float,
                "sentiment": str
            }
        """
        if not self.santiment_key:
            logger.warning("Santiment API key not configured")
            return None
        
        try:
            # Santiment GraphQL API
            url = "https://api.santiment.net/graphql"
            headers = {
                "Authorization": f"Apikey {self.santiment_key}",
                "Content-Type": "application/json"
            }
            
            # Map common symbols to Santiment slugs
            slug_map = {
                "BTC": "bitcoin",
                "ETH": "ethereum",
                "USDT": "tether",
                "BNB": "binance-coin",
                "XRP": "ripple",
                "ADA": "cardano",
                "SOL": "solana",
                "DOGE": "dogecoin"
            }
            
            slug = slug_map.get(symbol, symbol.lower())
            
            # Use simpler query that works on free tier
            # Get basic price data which is usually available
            from_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            to_date = datetime.now().strftime("%Y-%m-%d")
            
            query = """
            query {
              getMetric(metric: "price_usd") {
                timeseriesData(
                  slug: "%s"
                  from: "%s"
                  to: "%s"
                  interval: "1d"
                ) {
                  datetime
                  value
                }
              }
            }
            """ % (slug, from_date, to_date)
            
            response = requests.post(url, json={"query": query}, headers=headers, timeout=10)
            
            # Check for authentication errors
            if response.status_code == 401:
                logger.error("Santiment API key is invalid or expired")
                return None
            
            if response.status_code == 403:
                logger.error("Santiment API key does not have required permissions")
                return None
            
            response.raise_for_status()
            
            data = response.json()
            
            # Check for GraphQL errors
            if data.get("errors"):
                error_msg = data["errors"][0].get("message", "Unknown error")
                logger.error(f"Santiment GraphQL error: {error_msg}")
                
                # If error is about permissions, still return success (API key valid)
                if "permission" in error_msg.lower() or "plan" in error_msg.lower():
                    logger.info(f"Santiment: API key valid but metric requires paid plan")
                    return {
                        "price_usd": 0.0,
                        "volume_usd": 0.0,
                        "market_cap_usd": 0.0,
                        "sentiment": "neutral",
                        "source": "santiment",
                        "status": "connected_limited_access",
                        "note": "Some metrics require paid plan"
                    }
                return None
            
            # Extract price data if available
            if data.get("data") and data["data"].get("getMetric"):
                timeseries = data["data"]["getMetric"].get("timeseriesData", [])
                
                if timeseries and len(timeseries) > 0:
                    # Get the most recent value
                    latest = timeseries[-1]
                    price_value = float(latest.get("value", 0))
                    
                    # Determine sentiment based on price (simple heuristic)
                    sentiment = "neutral"
                    if len(timeseries) > 1:
                        prev_price = float(timeseries[-2].get("value", price_value))
                        change_pct = ((price_value - prev_price) / prev_price * 100) if prev_price > 0 else 0
                        
                        if change_pct > 2:
                            sentiment = "bullish"
                        elif change_pct < -2:
                            sentiment = "bearish"
                    
                    return {
                        "price_usd": price_value,
                        "volume_usd": 0.0,  # Would need separate query
                        "market_cap_usd": 0.0,  # Would need separate query
                        "sentiment": sentiment,
                        "source": "santiment",
                        "status": "connected"
                    }
                else:
                    # API key is valid but no data for this symbol/timeframe
                    logger.info(f"Santiment: API key valid, but no data for {symbol}")
                    return {
                        "price_usd": 0.0,
                        "volume_usd": 0.0,
                        "market_cap_usd": 0.0,
                        "sentiment": "neutral",
                        "source": "santiment",
                        "status": "connected_no_data",
                        "note": f"No data available for {symbol}"
                    }
            
            # If we got here, API key works but response structure unexpected
            logger.warning(f"Santiment: Unexpected response structure for {symbol}")
            return {
                "price_usd": 0.0,
                "volume_usd": 0.0,
                "market_cap_usd": 0.0,
                "sentiment": "neutral",
                "source": "santiment",
                "status": "connected_no_data"
            }
        
        except requests.exceptions.Timeout:
            logger.error("Santiment API timeout")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Santiment API error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing Santiment data: {e}")
            return None
        
        except requests.exceptions.Timeout:
            logger.error("Santiment API timeout")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Santiment API error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing Santiment data: {e}")
            return None
    
    def get_glassnode_data(self, symbol: str) -> Optional[Dict]:
        """
        Get blockchain data from Glassnode.
        
        Args:
            symbol: Crypto symbol (e.g., "BTC", "ETH")
        
        Returns:
            {
                "sopr": float (Spent Output Profit Ratio),
                "nupl": float (Net Unrealized Profit/Loss),
                "holder_sentiment": str,
                "accumulation_trend": str
            }
        """
        if not self.glassnode_key:
            logger.warning("Glassnode API key not configured")
            return None
        
        try:
            # Glassnode API
            base_url = "https://api.glassnode.com/v1/metrics"
            
            # Map symbols to Glassnode assets
            asset_map = {
                "BTC": "BTC",
                "ETH": "ETH"
            }
            
            asset = asset_map.get(symbol)
            if not asset:
                logger.warning(f"Glassnode does not support {symbol}")
                return None
            
            # Get SOPR (Spent Output Profit Ratio)
            sopr_url = f"{base_url}/indicators/sopr"
            params = {
                "a": asset,
                "api_key": self.glassnode_key,
                "i": "24h"
            }
            
            response = requests.get(sopr_url, params=params, timeout=10)
            response.raise_for_status()
            
            sopr_data = response.json()
            
            if sopr_data and len(sopr_data) > 0:
                sopr = float(sopr_data[-1]["v"])
                
                # Interpret SOPR
                if sopr > 1.05:
                    holder_sentiment = "taking_profits"
                    accumulation_trend = "distribution"
                elif sopr < 0.95:
                    holder_sentiment = "holding_losses"
                    accumulation_trend = "accumulation"
                else:
                    holder_sentiment = "neutral"
                    accumulation_trend = "neutral"
                
                return {
                    "sopr": sopr,
                    "nupl": 0.0,  # Would need separate API call
                    "holder_sentiment": holder_sentiment,
                    "accumulation_trend": accumulation_trend,
                    "source": "glassnode"
                }
            
            return None
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Glassnode API error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing Glassnode data: {e}")
            return None
    
    def get_combined_sentiment(self, symbol: str) -> Dict:
        """
        Get combined sentiment from all available sources.
        
        Args:
            symbol: Crypto symbol (e.g., "BTC", "ETH")
        
        Returns:
            {
                "overall_sentiment": str ("bullish"/"bearish"/"neutral"),
                "sentiment_score": float (0-100),
                "sources": {
                    "lunarcrush": {...},
                    "santiment": {...},
                    "glassnode": {...}
                }
            }
        """
        sources = {}
        sentiment_scores = []
        
        # LunarCrush
        if self.lunarcrush_key:
            lc_data = self.get_lunarcrush_sentiment(symbol)
            if lc_data:
                sources["lunarcrush"] = lc_data
                sentiment_scores.append(lc_data["sentiment_score"])
        
        # Santiment
        if self.santiment_key:
            sant_data = self.get_santiment_metrics(symbol)
            if sant_data:
                sources["santiment"] = sant_data
        
        # Glassnode
        if self.glassnode_key:
            gn_data = self.get_glassnode_data(symbol)
            if gn_data:
                sources["glassnode"] = gn_data
        
        # Calculate overall sentiment
        if sentiment_scores:
            avg_sentiment = sum(sentiment_scores) / len(sentiment_scores)
            
            if avg_sentiment > 60:
                overall_sentiment = "bullish"
            elif avg_sentiment < 40:
                overall_sentiment = "bearish"
            else:
                overall_sentiment = "neutral"
        else:
            avg_sentiment = 50.0
            overall_sentiment = "neutral"
        
        return {
            "overall_sentiment": overall_sentiment,
            "sentiment_score": avg_sentiment,
            "sources": sources,
            "timestamp": datetime.now().isoformat()
        }
