export interface Signal {
  id: string
  symbol: string
  signal_type: 'BUY' | 'SELL'
  confidence: number
  risk_score: number
  win_probability?: number | null
  entry_price: number | null
  stop_loss: number | null
  take_profit: Array<{ price: number; percentage: number }> | null
  reasoning: string | null
  indicators: Record<string, any> | null
  features?: Record<string, number | null> | null
  model_metadata?: {
    model_probability?: number | null
    feature_snapshot?: Record<string, number | null>
    missing_features?: string[]
    model_metrics?: Record<string, number | null>
  } | null
  profit_ratio?: number | null
  kelly_fraction?: number | null
  created_at: string
}

export interface User {
  id: string
  email: string
  subscription_tier: string
}

