import axios from "axios"

const baseURL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
export const api = axios.create({ baseURL })

export async function login(username: string, password: string) {
  const body = new URLSearchParams()
  body.set("username", username)
  body.set("password", password)
  return api.post("/api/v1/auth/login", body, { headers: { "Content-Type": "application/x-www-form-urlencoded" } })
}

export function setAuth(token?: string) {
  if (token) api.defaults.headers.common.Authorization = `Bearer ${token}`
  else delete api.defaults.headers.common.Authorization
}

export async function getSignals(limit = 50, symbol?: string) {
  const res = await api.get("/api/v1/signals", { params: { limit, symbol } })
  return res.data
}

export async function getSignal(id: string) {
  const res = await api.get(`/api/v1/signals/${id}`)
  return res.data
}

export async function getKlines(symbol: string, interval = "1h", limit = 200) {
  const res = await api.get("/api/v1/signals/klines", { params: { symbol, interval, limit } })
  return res.data as { symbol: string; interval: string; candles: { time: number; open: number; high: number; low: number; close: number; volume: number }[] }
}

export async function generateSignal(symbol: string, strategy: string = "ml") {
  const res = await api.post(`/api/v1/signals/generate/${symbol}`, undefined, { params: { strategy } })
  return res.data
}

export async function openPositionFromSignal(signalId: string) {
  const res = await api.post(`/api/v1/trading/open_from_signal/${signalId}`)
  return res.data
}

export async function startBot(symbols: string[], strategy: string, intervalSeconds: number, autoTrade: boolean, baseCapital?: number) {
  const res = await api.post(`/api/v1/trading/bot/start`, { symbols, strategy, interval_seconds: intervalSeconds, auto_trade: autoTrade, base_capital: baseCapital })
  return res.data
}

export async function stopBot() {
  const res = await api.post(`/api/v1/trading/bot/stop`)
  return res.data
}

export async function botStatus() {
  const res = await api.get(`/api/v1/trading/bot/status`)
  return res.data as { running: boolean; config?: any }
}

export async function getActiveBots() {
  const res = await api.get(`/api/v1/bot/bots/list`)
  return res.data as { bots: Record<string, any> }
}

export async function getPositions() {
  const res = await api.get(`/api/v1/trading/positions`)
  return res.data as Array<{ id: string; symbol: string; entry_price: number; quantity: number; stop_loss?: number; take_profit?: number; status: string; pnl: number; created_at: string; closed_at?: string }>
}

export async function closePosition(id: string) {
  const res = await api.post(`/api/v1/trading/close/${id}`)
  return res.data
}

export async function runBacktest(symbol: string, strategy: string, interval = "1h", window = 500) {
  const res = await api.post(`/api/v1/backtest/run`, { symbol, strategy, interval, window })
  return res.data as { symbol: string; strategy: string; interval: string; metrics: { trades: number; win_rate: number; pnl: number; max_drawdown: number; ratio: number } }
}

export async function optimizeSymbol(symbol: string) {
  const res = await api.post(`/api/v1/backtest/optimize`, { symbol })
  return res.data as { symbol: string; recommendation: { strategy: string; interval_seconds: number; base_capital: number }; metrics: { trades: number; win_rate: number; pnl: number; max_drawdown: number; ratio: number } }
}

export async function getTradePlan(signalId: string, baseCapital = 1000, riskPct = 0.01) {
  const res = await api.get(`/api/v1/signals/plan/${signalId}`, { params: { base_capital: baseCapital, risk_pct: riskPct } })
  return res.data as { symbol: string; signal_id: string; entry: number; stop: number; R: number; recommended_qty: number; risk_at_stop: number; kelly: number; tps: Array<{ label: string; price: number; multiple: number }>; alignment: string }
}

export async function getSettings() {
  const res = await api.get(`/api/v1/settings/`)
  return res.data as { id: string; user_id: string; intel_integrations: any; exchange_integrations: any; preferences: any }
}

export async function updateSettings(payload: { intel_integrations?: any; exchange_integrations?: any; preferences?: any }) {
  const res = await api.post(`/api/v1/settings/`, payload)
  return res.data
}

// ============================================
// HIGH-PRIORITY FUNCTIONS (NEW)
// ============================================

// Bot Management
export async function createBot(config: {
  name: string;
  strategy: string;
  pairs: string[][];
  [key: string]: any;
}) {
  const res = await api.post(`/api/v1/bot/bots/create`, config)
  return res.data as { status: string; bot_id: string; message: string }
}

export async function getBotStatus(botId: string) {
  const res = await api.get(`/api/v1/bot/bots/${botId}/status`)
  return res.data
}

export async function stopBotById(botId: string) {
  const res = await api.post(`/api/v1/bot/bots/${botId}/stop`)
  return res.data as { status: string; message: string }
}

export async function getStrategies() {
  const res = await api.get(`/api/v1/bot/strategies`)
  return res.data as {
    strategies: Array<{
      id: string;
      name: string;
      description: string;
      win_rate_target: string;
      risk_level: string;
      parameters: Array<any>;
    }>
  }
}

// Performance
export async function getBotPerformance(botId: string) {
  const res = await api.get(`/api/v1/performance/${botId}/stats`)
  return res.data as {
    bot_id: string;
    total_pnl: number;
    total_trades: number;
    winning_trades: number;
    losing_trades: number;
    win_rate: number;
    sharpe_ratio: number;
    max_drawdown: number;
    profit_factor: number;
  }
}

export async function getBotEquityCurve(botId: string) {
  const res = await api.get(`/api/v1/performance/${botId}/equity`)
  return res.data as {
    bot_id: string;
    equity_curve: Array<{
      date: string;
      total_equity: number;
      daily_pnl: number;
    }>
  }
}

// Auth
export async function register(username: string, email: string, password: string) {
  const res = await api.post(`/api/v1/auth/register`, { username, email, password })
  return res.data as { id: string; username: string; email: string }
}

export async function getCurrentUser() {
  const res = await api.get(`/api/v1/auth/me`)
  return res.data as { id: string; username: string; email: string }
}

// Sentiment
export async function getSentiment(symbol: string) {
  const res = await api.get(`/api/v1/sentiment/${symbol}`)
  return res.data as {
    symbol: string;
    sentiment_score: number;
    social_volume: number;
    news_sentiment: number;
    sources: string[];
  }
}

// ============================================
// MEDIUM-PRIORITY FUNCTIONS (NEW)
// ============================================

// Pairs Trading
export async function scanPairs(symbols?: string[], minCorrelation = 0.7, minCointegration = 0.05) {
  const res = await api.get(`/api/v1/pairs/scan`, {
    params: { symbols: symbols?.join(','), min_correlation: minCorrelation, min_cointegration: minCointegration }
  })
  return res.data as {
    pairs: Array<{
      symbol_a: string;
      symbol_b: string;
      correlation: number;
      cointegration_pvalue: number;
      beta: number;
      spread_mean: number;
      spread_std: number;
    }>
  }
}

export async function analyzePair(symbolA: string, symbolB: string) {
  const res = await api.get(`/api/v1/pairs/analyze/${symbolA}/${symbolB}`)
  return res.data as {
    symbol_a: string;
    symbol_b: string;
    correlation: number;
    cointegration_pvalue: number;
    beta: number;
    current_spread: number;
    z_score: number;
    signal: string;
  }
}

export async function getLivePairData(symbolA: string, symbolB: string) {
  const res = await api.get(`/api/v1/pairs/live/${symbolA}/${symbolB}`)
  return res.data
}

export async function executePairsTrade(request: {
  symbol_a: string;
  symbol_b: string;
  signal: string;
  beta: number;
  capital: number;
  slippage_tolerance?: number;
}) {
  const res = await api.post(`/api/v1/pairs/execute`, request)
  return res.data
}

export async function closePairsPosition(request: {
  symbol_a: string;
  symbol_b: string;
  quantity_a: number;
  quantity_b: number;
  original_signal: string;
}) {
  const res = await api.post(`/api/v1/pairs/close`, request)
  return res.data
}

// Advanced Sentiment
export async function getLunarCrushData(symbol: string) {
  const res = await api.get(`/api/v1/sentiment/${symbol}/lunarcrush`)
  return res.data
}

export async function getSantimentData(symbol: string) {
  const res = await api.get(`/api/v1/sentiment/${symbol}/santiment`)
  return res.data
}

export async function getGlassnodeData(symbol: string) {
  const res = await api.get(`/api/v1/sentiment/${symbol}/glassnode`)
  return res.data
}
