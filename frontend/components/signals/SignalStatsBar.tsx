'use client'

import { useMemo } from 'react'
import { Activity, TrendingUp, Users, Gauge, RefreshCcw } from 'lucide-react'
import { Signal } from '@/types'

interface SignalStatsBarProps {
  signals?: Signal[]
  isLoading: boolean
  onRefresh: () => void
  isRefreshing: boolean
  lastUpdated: Date | null
}

export function SignalStatsBar({
  signals,
  isLoading,
  onRefresh,
  isRefreshing,
  lastUpdated,
}: SignalStatsBarProps) {
  const metrics = useMemo(() => {
    if (!signals || signals.length === 0) {
      return {
        totalSignals: 0,
        avgConfidence: 0,
        avgWinProbability: 0,
        avgKelly: 0,
      }
    }

    const totalSignals = signals.length
    const confidenceSum = signals.reduce((acc, signal) => acc + (signal.confidence ?? 0), 0)
    const winProbabilitySum = signals.reduce((acc, signal) => acc + ((signal.win_probability ?? signal.confidence / 100) ?? 0), 0)
    const kellyValues = signals
      .map((signal) => signal.kelly_fraction ?? null)
      .filter((value): value is number => value !== null && value !== undefined)
    const avgKelly = kellyValues.length > 0 ? (kellyValues.reduce((acc, value) => acc + value, 0) / kellyValues.length) * 100 : 0

    return {
      totalSignals,
      avgConfidence: confidenceSum / totalSignals,
      avgWinProbability: (winProbabilitySum / totalSignals) * 100,
      avgKelly,
    }
  }, [signals])

  return (
    <div className="mb-8">
      <div className="flex flex-wrap items-center justify-between gap-4 mb-4">
        <div>
          <h2 className="text-xl font-semibold text-gray-900">Signal Overview</h2>
          <p className="text-sm text-gray-500">
            Last updated {lastUpdated ? lastUpdated.toLocaleTimeString() : '—'}
          </p>
        </div>
        <button
          onClick={onRefresh}
          disabled={isRefreshing || isLoading}
          className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:bg-blue-300"
        >
          {isRefreshing ? (
            <>
              <RefreshCcw className="h-4 w-4 animate-spin" />
              Refreshing...
            </>
          ) : (
            <>
              <RefreshCcw className="h-4 w-4" />
              Refresh Signals
            </>
          )}
        </button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          icon={Activity}
          label="Total Signals"
          value={metrics.totalSignals.toString()}
          sublabel="In current view"
        />
        <StatCard
          icon={TrendingUp}
          label="Avg Confidence"
          value={`${metrics.avgConfidence.toFixed(1)}%`}
          sublabel="Across displayed signals"
        />
        <StatCard
          icon={Gauge}
          label="Avg Win Probability"
          value={`${metrics.avgWinProbability.toFixed(1)}%`}
          sublabel="Model estimated"
        />
        <StatCard
          icon={Users}
          label="Avg Kelly Stake"
          value={`${metrics.avgKelly.toFixed(1)}%`}
          sublabel="Recommended allocation"
        />
      </div>
    </div>
  )
}

interface StatCardProps {
  icon: React.ComponentType<{ className?: string }>
  label: string
  value: string
  sublabel: string
}

function StatCard({ icon: Icon, label, value, sublabel }: StatCardProps) {
  return (
    <div className="bg-white rounded-lg border shadow-sm p-4">
      <div className="flex items-center gap-3">
        <div className="p-2 bg-blue-50 rounded-full">
          <Icon className="h-5 w-5 text-blue-600" />
        </div>
        <div>
          <div className="text-xs font-medium uppercase tracking-wide text-gray-500">{label}</div>
          <div className="text-xl font-semibold text-gray-900">{value}</div>
          <div className="text-xs text-gray-500 mt-1">{sublabel}</div>
        </div>
      </div>
    </div>
  )
}

