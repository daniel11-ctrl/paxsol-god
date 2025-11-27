"use client"
import { useEffect, useState } from "react"
import { getSignals, openPositionFromSignal, runBacktest } from "../lib/api"
import { useToast } from "../store/toast"

export default function RecommendationCard({ symbol }: { symbol: string }) {
  const toast = useToast()
  const [rec, setRec] = useState<any | null>(null)
  const [metrics, setMetrics] = useState<{ trades: number; win_rate: number; pnl: number; max_drawdown: number; ratio: number } | null>(null)
  const load = async () => { try { const data = await getSignals(1, symbol); setRec(data[0] || null) } catch { setRec(null) } }
  const refreshAnalysis = async () => { try { const res = await runBacktest(symbol, "momentum"); setMetrics(res.metrics) } catch { setMetrics(null) } }
  useEffect(() => { load() }, [symbol])
  useEffect(() => { refreshAnalysis() }, [symbol])
  if (!rec) return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <div className="text-sm font-medium">AI Trade Recommendations</div>
      <div className="mt-3 text-neutral-400 text-sm">No recommendations yet. Generate a signal.</div>
    </div>
  )
  const confidence = Math.round(rec.confidence ?? 0)
  const ratio = rec.profit_ratio ? Number(rec.profit_ratio).toFixed(2) : "-"
  const onExecute = async () => { try { await openPositionFromSignal(rec.id); toast.push("Trade executed", "success") } catch { toast.push("Execution failed (sign in?)", "error") } }
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <div className="text-sm font-medium">AI Trade Recommendations</div>
      <div className="mt-4 rounded-lg border border-neutral-800 bg-neutral-900/60 p-3">
        <div className="flex items-center justify-between">
          <div className="font-medium">{rec.symbol}</div>
          <div className={`px-2 py-1 text-xs rounded-full border ${rec.signal_type === "BUY" ? "bg-green-500/10 border-green-500/30 text-green-300" : "bg-red-500/10 border-red-500/30 text-red-300"}`}>{rec.signal_type}</div>
        </div>
        <div className="mt-2 text-xs text-neutral-300">{confidence}% confident</div>
        <div className="mt-2 grid grid-cols-2 gap-3 text-xs">
          <div><div className="text-neutral-400">Entry</div><div>{rec.entry_price ? Number(rec.entry_price).toFixed(2) : "-"}</div></div>
          <div><div className="text-neutral-400">Ratio</div><div>{ratio}x</div></div>
        </div>
        <div className="mt-3 text-xs text-neutral-400 line-clamp-3">{rec.reasoning || "Model reasoning not available"}</div>
        {metrics && (
          <div className="mt-3 grid grid-cols-2 gap-3 text-xs">
            <div><div className="text-neutral-400">Win Rate</div><div>{metrics.win_rate}%</div></div>
            <div><div className="text-neutral-400">Trades</div><div>{metrics.trades}</div></div>
            <div><div className="text-neutral-400">P&L</div><div>{metrics.pnl.toFixed(4)}</div></div>
            <div><div className="text-neutral-400">Max DD</div><div>{metrics.max_drawdown}%</div></div>
          </div>
        )}
        <div className="mt-3 flex items-center gap-2">
          <button onClick={onExecute} className="rounded-md bg-red-500/20 hover:bg-red-500/30 border border-red-500/40 px-3 py-2 text-xs">Execute Trade</button>
          <button onClick={refreshAnalysis} className="rounded-md bg-white/10 hover:bg-white/20 border border-neutral-700 px-3 py-2 text-xs">Refresh AI Analysis</button>
        </div>
      </div>
    </div>
  )
}