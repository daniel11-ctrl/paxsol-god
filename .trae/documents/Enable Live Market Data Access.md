## What You Need
- A reliable market data source (exchange APIs or aggregators). Common choices:
  - Binance (spot/futures) — broad coverage, REST + WebSocket
  - CCXT (unified exchange client) — simplifies multi-exchange access
  - Data APIs: CoinAPI, Kaiko, TwelveData — commercial SLAs
- API credentials for higher rate limits and private endpoints
  - `BINANCE_API_KEY`, `BINANCE_API_SECRET` in backend `.env`
- Configuration to switch from sandbox synthetic data to live
  - `SANDBOX=False` in backend `.env`: `backend/app/config.py:23–25`
- Resilience and compliance basics
  - Rate limiting, retries/backoff, caching (Redis), and secure secret handling; no keys in logs

## Backend Changes
1. Configuration
- Add `BINANCE_API_KEY`, `BINANCE_API_SECRET`; set `SANDBOX=False` in `backend/.env` (loaded by `backend/app/config.py:32–35`)
2. Data Access
- Keep current Binance client path: `PriceCollector` uses live client when `sandbox=False` (`backend/app/signal_generator/data_collectors/price_collector.py:11–13`)
- Extend `PriceCollector` to support an `exchange` param and optional CCXT backend for multi-exchange support
- Add caching (Redis) for OHLCV responses with TTL (e.g., 15–60s per interval) to avoid provider rate limits
3. Streaming (optional for live updates)
- Add WebSocket/SSE endpoint (e.g., `/ws/prices`) that relays exchange kline streams to the frontend
- Graceful fallbacks to REST OHLCV if WebSocket disconnects
4. API surface
- Enhance `GET /api/v1/signals/klines` with `exchange` param and validation (`backend/app/api/v1/signals.py:61–86`)
- Keep signals generation using live OHLCV via `SignalEngine` (`backend/app/signal_generator/engine.py:28–33`)
5. Observability
- Add provider status/health checks and structured errors; log only non-sensitive details

## Frontend Changes
1. Configuration
- Ensure `NEXT_PUBLIC_API_URL` points to the reachable backend (already set)
2. UI/UX
- Add exchange selector and symbol validation to `Controls` component
- Optional: use WebSocket to stream candles into `Chart` for near-real-time updates; otherwise poll `klines`
- Surface provider status (e.g., badge) and show fallbacks when provider is unavailable

## Verification
- Toggle to live: set `SANDBOX=False`, provide Binance keys, restart backend
- Call `GET /api/v1/signals/klines?symbol=BTCUSDT` and confirm non-synthetic candles
- Generate a signal (`POST /api/v1/signals/generate/BTCUSDT`), verify confidence/risk look reasonable
- Open a signal page; confirm charts load and UI elements render
- Test rate limiting by rapid requests; confirm caching reduces provider calls

## Next Steps (Implementation)
1. Update backend `.env` and config for live mode
2. Add exchange/caching options to `PriceCollector` and `klines` route
3. Optionally add WebSocket streaming endpoint and frontend subscription support
4. Validate end-to-end with live candles and generated signals