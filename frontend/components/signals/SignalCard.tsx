'use client'

import { Signal } from '@/types'
import { TrendingUp, TrendingDown, Brain, Wallet } from 'lucide-react'

interface SignalCardProps {
  signal: Signal
}

export function SignalCard({ signal }: SignalCardProps) {
  const isBuy = signal.signal_type === 'BUY'
  const confidenceColor = signal.confidence >= 70 ? 'text-green-600' : signal.confidence >= 50 ? 'text-yellow-600' : 'text-red-600'
  const riskColor = signal.risk_score <= 3 ? 'text-green-600' : signal.risk_score <= 6 ? 'text-yellow-600' : 'text-red-600'
  const winProbability = signal.win_probability ?? (signal.confidence ? signal.confidence / 100 : null)
  const kellyPct = signal.kelly_fraction ? signal.kelly_fraction * 100 : null

  return (
    <div className="bg-white rounded-lg shadow-sm border p-6 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className={`p-2 rounded-lg ${isBuy ? 'bg-green-100' : 'bg-red-100'}`}>
            {isBuy ? (
              <TrendingUp className={`w-5 h-5 ${isBuy ? 'text-green-600' : 'text-red-600'}`} />
            ) : (
              <TrendingDown className="w-5 h-5 text-red-600" />
            )}
          </div>
          <div>
            <h3 className="text-xl font-bold text-gray-900">{signal.symbol}</h3>
            <span className={`text-sm font-semibold ${isBuy ? 'text-green-600' : 'text-red-600'}`}>
              {signal.signal_type}
            </span>
          </div>
        </div>
        <div className="text-right space-y-1">
          {winProbability !== null && winProbability !== undefined && (
            <div>
              <div className="flex items-center justify-end gap-1 text-xs text-gray-500">
                <Brain className="h-3 w-3 text-indigo-500" />
                Model Prob.
              </div>
              <div className="text-lg font-semibold text-indigo-600">
                {(winProbability * 100).toFixed(1)}%
              </div>
            </div>
          )}
          <div>
            <div className="text-xs text-gray-500">Confidence</div>
            <div className={`text-sm font-semibold ${confidenceColor}`}>
            {signal.confidence.toFixed(0)}%
            </div>
          </div>
        </div>
      </div>

      {signal.reasoning && (
        <p className="text-sm text-gray-600 mb-4">{signal.reasoning}</p>
      )}

      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-4">
        {signal.entry_price && (
          <div>
            <div className="text-xs text-gray-500 mb-1">Entry Price</div>
            <div className="text-sm font-semibold">${signal.entry_price.toLocaleString()}</div>
          </div>
        )}
        {signal.stop_loss && (
          <div>
            <div className="text-xs text-gray-500 mb-1">Stop Loss</div>
            <div className="text-sm font-semibold text-red-600">${signal.stop_loss.toLocaleString()}</div>
          </div>
        )}
        {signal.take_profit && signal.take_profit.length > 0 && (
          <div>
            <div className="text-xs text-gray-500 mb-1">Take Profit</div>
            <div className="text-sm font-semibold text-green-600">
              ${signal.take_profit[0].price.toLocaleString()}
            </div>
          </div>
        )}
        <div>
          <div className="text-xs text-gray-500 mb-1">Risk Score</div>
          <div className={`text-sm font-semibold ${riskColor}`}>
            {signal.risk_score}/10
          </div>
        </div>
        {signal.profit_ratio && (
          <div>
            <div className="text-xs text-gray-500 mb-1">Reward / Risk</div>
            <div className="text-sm font-semibold text-blue-600">
              {signal.profit_ratio.toFixed(2)}x
            </div>
          </div>
        )}
        {kellyPct !== null && (
          <div>
            <div className="text-xs text-gray-500 mb-1 flex items-center gap-1">
              <Wallet className="h-3 w-3 text-emerald-500" />
              Kelly Stake
            </div>
            <div className="text-sm font-semibold text-emerald-600">
              {kellyPct.toFixed(1)}%
            </div>
          </div>
        )}
      </div>

      {(signal.indicators || signal.model_metadata) && (
        <div className="mt-4 pt-4 border-t">
          <div className="flex flex-col gap-3">
            {signal.indicators && (
              <div>
          <div className="text-xs text-gray-500 mb-2">Key Indicators:</div>
          <div className="flex flex-wrap gap-2">
            {signal.indicators.rsi && (
              <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                RSI: {signal.indicators.rsi.toFixed(2)}
              </span>
            )}
            {signal.indicators.macd && signal.indicators.macd.macd && (
              <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                MACD: {signal.indicators.macd.macd.toFixed(4)}
              </span>
            )}
            {signal.indicators.sma_20 && (
              <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                SMA20: ${signal.indicators.sma_20.toFixed(2)}
              </span>
                  )}
                </div>
              </div>
            )}
            {signal.model_metadata?.feature_snapshot && (
              <div>
                <div className="text-xs text-gray-500 mb-2">Model Drivers:</div>
                <div className="flex flex-wrap gap-2">
                  {Object.entries(signal.model_metadata.feature_snapshot)
                    .slice(0, 6)
                    .map(([key, value]) => (
                      <span key={key} className="px-2 py-1 bg-indigo-50 text-indigo-700 rounded text-xs">
                        {key}: {value?.toFixed(3)}
                      </span>
                    ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      <div className="mt-4 text-xs text-gray-400">
        {new Date(signal.created_at).toLocaleString()}
      </div>
    </div>
  )
}

