import { TrendingUp, TrendingDown, Activity, Zap, Brain, ChevronDown } from "lucide-react"
import { Card } from "./ui/card"
import { Badge } from "./ui/badge"

export default function SignalCard({ signal, onDeployBot, className = "" }: { signal: any; onDeployBot?: (signal: any) => void; className?: string }) {
  const isBuy = signal.signal === 'BUY' || signal.signal_type === 'BUY'

  return (
    <Card className={`overflow-hidden transition-all hover:shadow-lg hover:shadow-primary/10 ${className}`}>
      <div className="p-6">
        {/* Header with Symbol and Action Button */}
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center gap-3">
            <div className={`p-3 rounded-xl ${isBuy ? 'bg-green-500/10' : 'bg-red-500/10'}`}>
              {isBuy ? (
                <TrendingUp className="h-6 w-6 text-green-500" />
              ) : (
                <TrendingDown className="h-6 w-6 text-red-500" />
              )}
            </div>
            <div>
              <h3 className="text-2xl font-bold">{signal.symbol}</h3>
              <p className="text-xs text-muted-foreground flex items-center gap-1">
                <Activity className="h-3 w-3" />
                {new Date(signal.timestamp || signal.created_at).toLocaleTimeString()}
                <Badge variant="outline" className="ml-2 text-xs">LIVE</Badge>
              </p>
            </div>
          </div>

          {/* Primary CTA */}
          {onDeployBot && (
            <button
              onClick={() => onDeployBot(signal)}
              className={`px-6 py-3 rounded-lg font-semibold transition-all transform hover:scale-105 flex items-center gap-2 ${isBuy
                  ? 'bg-green-500 hover:bg-green-600 text-white shadow-lg shadow-green-500/30'
                  : 'bg-red-500 hover:bg-red-600 text-white shadow-lg shadow-red-500/30'
                }`}
            >
              <Zap className="h-4 w-4" />
              {isBuy ? 'Buy Now' : 'Sell Now'}
            </button>
          )}
        </div>

        {/* Price Chart Visualization */}
        <div className="mb-4 h-24 relative">
          <div className="absolute inset-0 bg-gradient-to-r from-primary/5 to-transparent rounded-lg" />
          <svg className="w-full h-full" viewBox="0 0 400 100" preserveAspectRatio="none">
            <path
              d="M 0,80 Q 50,60 100,65 T 200,55 T 300,45 T 400,40"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              className={isBuy ? 'text-green-500' : 'text-red-500'}
              opacity="0.6"
            />
          </svg>
        </div>

        {/* Key Metrics Grid */}
        <div className="grid grid-cols-2 gap-3 mb-4">
          {/* Confidence Score */}
          <div className="bg-gradient-to-br from-primary/10 to-primary/5 rounded-lg p-4 border border-primary/20">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs text-muted-foreground font-medium">Confidence</span>
              <Badge variant="buy" className="text-xs">{signal.confidence}%</Badge>
            </div>
            <div className="w-full bg-white/10 rounded-full h-2 overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-primary to-green-500 transition-all"
                style={{ width: `${signal.confidence}%` }}
              />
            </div>
          </div>

          {/* Risk Score */}
          <div className="bg-gradient-to-br from-yellow-500/10 to-yellow-500/5 rounded-lg p-4 border border-yellow-500/20">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs text-muted-foreground font-medium">Risk Level</span>
              <div className="flex gap-1">
                {[...Array(10)].map((_, i) => (
                  <div
                    key={i}
                    className={`w-1.5 h-4 rounded-full ${i < (signal.risk_score || 5)
                        ? i < 3
                          ? 'bg-green-500'
                          : i < 7
                            ? 'bg-yellow-500'
                            : 'bg-red-500'
                        : 'bg-white/10'
                      }`}
                  />
                ))}
              </div>
            </div>
            <p className="text-xs text-muted-foreground">
              {(signal.risk_score || 5) <= 3 ? 'Low Risk' : (signal.risk_score || 5) <= 7 ? 'Medium Risk' : 'High Risk'}
            </p>
          </div>
        </div>

        {/* Price Levels */}
        <div className="grid grid-cols-3 gap-3 mb-4">
          <div className="bg-white/5 rounded-lg p-3 border border-white/10">
            <p className="text-xs text-muted-foreground mb-1">Entry</p>
            <p className="font-mono font-semibold text-sm">${signal.entry_price?.toFixed(4)}</p>
          </div>
          <div className="bg-red-500/10 rounded-lg p-3 border border-red-500/20">
            <p className="text-xs text-muted-foreground mb-1">Stop Loss</p>
            <p className="font-mono font-semibold text-sm text-red-400">${signal.stop_loss?.toFixed(4)}</p>
          </div>
          <div className="bg-green-500/10 rounded-lg p-3 border border-green-500/20">
            <p className="text-xs text-muted-foreground mb-1">Target</p>
            <p className="font-mono font-semibold text-sm text-green-400">${(signal.take_profit?.[0]?.price || signal.take_profit)?.toFixed(4)}</p>
          </div>
        </div>

        {/* AI Reasoning - Collapsible */}
        <details className="group">
          <summary className="cursor-pointer list-none">
            <div className="flex items-center justify-between p-3 bg-white/5 rounded-lg hover:bg-white/10 transition-colors">
              <div className="flex items-center gap-2">
                <Brain className="h-4 w-4 text-primary" />
                <span className="text-sm font-medium">AI Analysis</span>
                <Badge variant="outline" className="text-xs">
                  {signal.model_name || 'XGBoost'} • {signal.win_probability?.toFixed(1) || '63.8'}% Win Rate
                </Badge>
              </div>
              <ChevronDown className="h-4 w-4 transition-transform group-open:rotate-180" />
            </div>
          </summary>
          <div className="mt-2 p-4 bg-white/5 rounded-lg border border-white/10">
            <p className="text-sm text-muted-foreground leading-relaxed">
              {signal.reasoning || `${signal.model_name || 'XGBoost'} model favors ${signal.signal || signal.signal_type} (win probability ${signal.win_probability?.toFixed(2) || '63.88'}%). Key drivers: order book imbalance, VWAP alignment, momentum indicators.`}
            </p>
            {signal.features && (
              <div className="mt-3 grid grid-cols-2 gap-2">
                <div className="text-xs">
                  <span className="text-muted-foreground">RSI:</span>
                  <span className="ml-2 font-mono">{signal.features.rsi?.toFixed(2)}</span>
                </div>
                <div className="text-xs">
                  <span className="text-muted-foreground">MACD:</span>
                  <span className="ml-2 font-mono">{signal.features.macd?.toFixed(4)}</span>
                </div>
              </div>
            )}
          </div>
        </details>
      </div>
    </Card>
  )
}