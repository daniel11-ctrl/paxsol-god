'use client'

import { useQuery } from '@tanstack/react-query'
import { signalsApi } from '@/lib/api'
import { Signal } from '@/types'
import { SignalCard } from './SignalCard'
import { SignalDetailModal } from './SignalDetailModal'
import { SignalStatsBar } from './SignalStatsBar'
import { useMemo, useState } from 'react'
import toast from 'react-hot-toast'
import { Clock, Flame, PlusCircle } from 'lucide-react'

export function SignalFeed() {
  const [symbolFilter, setSymbolFilter] = useState<string>('')
  const [selectedSymbol, setSelectedSymbol] = useState<string>('')
  const [selectedSignalId, setSelectedSignalId] = useState<string | null>(null)
  const [previewSignal, setPreviewSignal] = useState<Signal | null>(null)
  const [detailOpen, setDetailOpen] = useState(false)
  const [isGeneratingSymbol, setIsGeneratingSymbol] = useState<string | null>(null)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)

  const { data: signals = [], isLoading, isFetching, refetch } = useQuery({
    queryKey: ['signals', selectedSymbol],
    queryFn: () => signalsApi.getSignals(50, selectedSymbol || undefined),
    onSuccess: () => setLastUpdated(new Date()),
  })

  const watchlistSymbols = [
    { symbol: 'BTCUSDT', label: 'Bitcoin' },
    { symbol: 'ETHUSDT', label: 'Ethereum' },
    { symbol: 'SOLUSDT', label: 'Solana' },
    { symbol: 'BNBUSDT', label: 'BNB' },
    { symbol: 'ADAUSDT', label: 'Cardano' },
    { symbol: 'AVAXUSDT', label: 'Avalanche' },
  ]

  const latestBySymbol = useMemo(() => {
    const map = new Map<string, Signal>()
    signals.forEach((signal) => {
      if (!map.has(signal.symbol)) {
        map.set(signal.symbol, signal)
      }
    })
    return map
  }, [signals])

  const handleViewDetails = (signal: Signal) => {
    setPreviewSignal(signal)
    setSelectedSignalId(signal.id)
    setDetailOpen(true)
  }

  const handleGenerateSignal = async (symbol: string) => {
    try {
      setIsGeneratingSymbol(symbol)
      await signalsApi.generateSignal(symbol)
      toast.success(`Signal generated for ${symbol}`)
      refetch()
    } catch (error) {
      console.error('Error generating signal:', error)
      toast.error(`Failed to generate signal for ${symbol}`)
    } finally {
      setIsGeneratingSymbol(null)
    }
  }

  return (
    <div className="space-y-8">
      <SignalStatsBar
        signals={signals}
        isLoading={isLoading}
        onRefresh={() => refetch()}
        isRefreshing={isFetching}
        lastUpdated={lastUpdated}
      />

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        <aside className="lg:col-span-1 space-y-6">
          <div className="bg-white border rounded-xl p-4 shadow-sm">
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Watchlist</h3>
            <div className="space-y-3">
              {watchlistSymbols.map(({ symbol, label }) => {
                const latest = latestBySymbol.get(symbol)
                const isRecent = latest ? Date.now() - new Date(latest.created_at).getTime() < 60 * 60 * 1000 : false
                return (
                  <div key={symbol} className={`p-3 rounded-lg border ${selectedSymbol === symbol ? 'border-blue-500 bg-blue-50' : 'border-gray-200'}`}>
                    <div className="flex items-center justify-between">
    <div>
                        <div className="text-sm font-semibold text-gray-800">{symbol}</div>
                        <div className="text-xs text-gray-500">{label}</div>
                      </div>
                      {isRecent && (
                        <span className="flex items-center gap-1 text-xs text-emerald-600">
                          <Flame className="h-3 w-3" />
                          Fresh
                        </span>
                      )}
                    </div>
                    <div className="mt-3 flex items-center gap-2">
                      <button
                        onClick={() => setSelectedSymbol(symbol)}
                        className="flex-1 text-xs px-2 py-1 bg-gray-100 text-gray-700 rounded hover:bg-gray-200"
                      >
                        View
                      </button>
                      <button
                        onClick={() => handleGenerateSignal(symbol)}
                        disabled={isGeneratingSymbol === symbol}
                        className="flex-1 text-xs px-2 py-1 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-blue-300"
                      >
                        {isGeneratingSymbol === symbol ? 'Generating...' : 'Generate'}
                      </button>
                    </div>
                    {latest && (
                      <div className="mt-2 text-xs text-gray-500 flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {new Date(latest.created_at).toLocaleTimeString()}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          </div>

          <div className="bg-white border rounded-xl p-4 shadow-sm">
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Custom Symbol</h3>
            <div className="space-y-3">
          <input
            type="text"
                placeholder="e.g., XRPUSDT"
            value={symbolFilter}
                onChange={(e) => setSymbolFilter(e.target.value.toUpperCase())}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && symbolFilter.trim() !== '') {
                    setSelectedSymbol(symbolFilter.trim().toUpperCase())
              }
            }}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
          />
              <div className="flex gap-2">
        <button
                  onClick={() => {
                    if (symbolFilter.trim()) {
                      handleGenerateSignal(symbolFilter.trim().toUpperCase())
                    }
                  }}
                  className="flex-1 inline-flex items-center justify-center gap-1 px-3 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
                  <PlusCircle className="h-4 w-4" />
                  Generate
        </button>
            <button
                  onClick={() => {
                    setSymbolFilter('')
                    setSelectedSymbol('')
                  }}
                  className="flex-1 px-3 py-2 text-sm bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
            >
                  Clear
            </button>
              </div>
        </div>
      </div>
        </aside>

        <section className="lg:col-span-3">
      {isLoading ? (
            <div className="text-center py-12 bg-white border rounded-xl">
          <p className="text-gray-600">Loading signals...</p>
        </div>
      ) : signals && signals.length > 0 ? (
        <div className="grid gap-4">
          {signals.map((signal: Signal) => (
                <button
                  key={signal.id}
                  type="button"
                  onClick={() => handleViewDetails(signal)}
                  className="text-left w-full"
                >
                  <SignalCard signal={signal} />
                </button>
          ))}
        </div>
      ) : (
            <div className="text-center py-12 bg-white border rounded-xl">
          <p className="text-gray-600">No signals found. Generate a signal to get started!</p>
        </div>
      )}
        </section>
        </div>

      <SignalDetailModal
        open={detailOpen}
        onClose={() => setDetailOpen(false)}
        signalId={selectedSignalId}
        previewSignal={previewSignal}
      />
    </div>
  )
}

