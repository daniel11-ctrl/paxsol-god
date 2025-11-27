"""
Trade Executor Service
Handles execution of both pairs trades and single-asset trades with slippage protection.
"""
import logging
from typing import Dict, Optional, Tuple
from app.signal_generator.data_collectors.price_collector import PriceCollector
from app.config import settings

logger = logging.getLogger(__name__)

class TradeExecutor:
    """
    Executes trading orders. Supports:
    1. Pairs Trading (Simultaneous Long + Short)
    2. Single Asset Trading (Long/Short)
    """
    
    def __init__(self):
        self.price_collector = PriceCollector(
            api_key=settings.BINANCE_API_KEY,
            api_secret=settings.BINANCE_API_SECRET
        )
    
    def calculate_position_sizes(
        self,
        symbol_a: str,
        symbol_b: str,
        beta: float,
        capital: float,
        max_risk_pct: float = 0.02
    ) -> Tuple[float, float]:
        """
        Calculate position sizes for pairs trading.
        """
        try:
            # Get current prices
            ticker_a = self.price_collector.client.get_symbol_ticker(symbol=symbol_a)
            ticker_b = self.price_collector.client.get_symbol_ticker(symbol=symbol_b)
            
            price_a = float(ticker_a['price'])
            price_b = float(ticker_b['price'])
            
            # Calculate position sizes based on beta
            # For market-neutral: value_a = beta * value_b
            # Split capital 50/50 between legs
            capital_per_leg = capital * 0.5
            
            # Calculate quantities
            quantity_a = capital_per_leg / price_a
            quantity_b = (capital_per_leg * beta) / price_b
            
            return (quantity_a, quantity_b)
            
        except Exception as e:
            logger.error(f"Error calculating position sizes: {e}")
            return (0.0, 0.0)
    
    def execute_pairs_trade(
        self,
        symbol_a: str,
        symbol_b: str,
        signal: str,
        beta: float,
        capital: float,
        slippage_tolerance: float = 0.001
    ) -> Dict:
        """
        Execute a pairs trade with simultaneous Long + Short orders.
        """
        try:
            # Calculate position sizes
            qty_a, qty_b = self.calculate_position_sizes(symbol_a, symbol_b, beta, capital)
            
            if qty_a == 0 or qty_b == 0:
                return {
                    "status": "error",
                    "message": "Failed to calculate position sizes"
                }
            
            # Determine order sides based on signal
            if signal == "LONG_SPREAD":
                # Long A, Short B
                side_a = "BUY"
                side_b = "SELL"
            elif signal == "SHORT_SPREAD":
                # Short A, Long B
                side_a = "SELL"
                side_b = "BUY"
            else:
                return {
                    "status": "error",
                    "message": f"Invalid signal: {signal}"
                }
            
            # Get current prices for limit orders (slippage protection)
            ticker_a = self.price_collector.client.get_symbol_ticker(symbol=symbol_a)
            ticker_b = self.price_collector.client.get_symbol_ticker(symbol=symbol_b)
            
            price_a = float(ticker_a['price'])
            price_b = float(ticker_b['price'])
            
            # Adjust prices for slippage
            if side_a == "BUY":
                limit_price_a = price_a * (1 + slippage_tolerance)
            else:
                limit_price_a = price_a * (1 - slippage_tolerance)
            
            if side_b == "BUY":
                limit_price_b = price_b * (1 + slippage_tolerance)
            else:
                limit_price_b = price_b * (1 - slippage_tolerance)
            
            # Execute orders
            logger.info(f"Executing pairs trade: {signal}")
            logger.info(f"{side_a} {qty_a} {symbol_a} @ {limit_price_a}")
            logger.info(f"{side_b} {qty_b} {symbol_b} @ {limit_price_b}")
            
            # Order A
            order_a = self.price_collector.client.create_order(
                symbol=symbol_a,
                side=side_a,
                type="LIMIT",
                timeInForce="GTC",
                quantity=qty_a,
                price=limit_price_a
            )
            
            # Order B
            try:
                order_b = self.price_collector.client.create_order(
                    symbol=symbol_b,
                    side=side_b,
                    type="LIMIT",
                    timeInForce="GTC",
                    quantity=qty_b,
                    price=limit_price_b
                )
            except Exception as e:
                # Rollback: Cancel order A if order B fails
                logger.error(f"Order B failed, cancelling Order A: {e}")
                try:
                    self.price_collector.client.cancel_order(
                        symbol=symbol_a,
                        orderId=order_a['orderId']
                    )
                except Exception as cancel_error:
                    logger.error(f"Failed to cancel Order A: {cancel_error}")
                
                return {
                    "status": "error",
                    "message": f"Order B failed: {e}",
                    "rollback": "Order A cancelled"
                }
            
            return {
                "status": "success",
                "signal": signal,
                "orders": {
                    "order_a": {
                        "symbol": symbol_a,
                        "side": side_a,
                        "quantity": qty_a,
                        "price": limit_price_a,
                        "orderId": order_a['orderId']
                    },
                    "order_b": {
                        "symbol": symbol_b,
                        "side": side_b,
                        "quantity": qty_b,
                        "price": limit_price_b,
                        "orderId": order_b['orderId']
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"Error executing pairs trade: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def close_pairs_position(
        self,
        symbol_a: str,
        symbol_b: str,
        quantity_a: float,
        quantity_b: float,
        original_signal: str
    ) -> Dict:
        """
        Close an existing pairs position by reversing the original trade.
        """
        try:
            # Reverse the original signal
            if original_signal == "LONG_SPREAD":
                # Was Long A, Short B -> Now Short A, Long B
                side_a = "SELL"
                side_b = "BUY"
            else:
                # Was Short A, Long B -> Now Long A, Short B
                side_a = "BUY"
                side_b = "SELL"
            
            # Execute market orders to close quickly
            order_a = self.price_collector.client.create_order(
                symbol=symbol_a,
                side=side_a,
                type="MARKET",
                quantity=quantity_a
            )
            
            order_b = self.price_collector.client.create_order(
                symbol=symbol_b,
                side=side_b,
                type="MARKET",
                quantity=quantity_b
            )
            
            return {
                "status": "success",
                "message": "Position closed",
                "orders": {
                    "order_a": order_a,
                    "order_b": order_b
                }
            }
            
        except Exception as e:
            logger.error(f"Error closing pairs position: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

    def execute_trade(
        self,
        symbol: str,
        side: str, # "BUY" or "SELL"
        quantity: float,
        order_type: str = "LIMIT",
        price: float = None,
        slippage_tolerance: float = 0.001
    ) -> Dict:
        """
        Execute a single asset trade.
        """
        try:
            if order_type == "LIMIT" and price is None:
                # Get current price if not provided
                ticker = self.price_collector.client.get_symbol_ticker(symbol=symbol)
                current_price = float(ticker['price'])
                
                if side == "BUY":
                    price = current_price * (1 + slippage_tolerance)
                else:
                    price = current_price * (1 - slippage_tolerance)
            
            logger.info(f"Executing trade: {side} {quantity} {symbol} @ {price if price else 'MARKET'}")
            
            params = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity
            }
            
            if order_type == "LIMIT":
                params["timeInForce"] = "GTC"
                params["price"] = "{:.8f}".format(price) # Ensure proper formatting
            
            order = self.price_collector.client.create_order(**params)
            
            return {
                "status": "success",
                "order": order
            }
            
        except Exception as e:
            logger.error(f"Error executing trade for {symbol}: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

    def close_position(
        self,
        symbol: str,
        quantity: float,
        side: str # "BUY" or "SELL" (side to close, i.e., opposite of open)
    ) -> Dict:
        """
        Close a single asset position.
        """
        try:
            logger.info(f"Closing position: {side} {quantity} {symbol}")
            
            order = self.price_collector.client.create_order(
                symbol=symbol,
                side=side,
                type="MARKET",
                quantity=quantity
            )
            
            return {
                "status": "success",
                "message": "Position closed",
                "order": order
            }
            
        except Exception as e:
            logger.error(f"Error closing position for {symbol}: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
