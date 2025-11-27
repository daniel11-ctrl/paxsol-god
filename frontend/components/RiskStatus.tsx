"use client"
import { useEffect, useState } from "react"
import { getSettings } from "../lib/api"

export default function RiskStatus() {
  const [prefs, setPrefs] = useState<any>()
  useEffect(() => { (async () => { try { const s = await getSettings(); setPrefs(s.preferences||{}) } catch {} })() }, [])
  if (!prefs) return null
  const enabled = !!prefs.trading_enabled
  const maxPos = prefs.risk?.max_positions
  const minConf = prefs.min_confidence
  const trailing = prefs.risk?.trailing_stop_pct
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-3 text-xs flex items-center gap-3">
      <div className={`px-2 py-1 rounded border ${enabled?"border-green-500/30 bg-green-500/10 text-green-300":"border-neutral-700 bg-neutral-800 text-neutral-300"}`}>{enabled?"Trading On":"Trading Off"}</div>
      <div className="text-neutral-400">Max Positions</div><div className="text-neutral-200">{maxPos ?? "-"}</div>
      <div className="text-neutral-400">Min Confidence</div><div className="text-neutral-200">{minConf ?? "-"}%</div>
      <div className="text-neutral-400">Trailing Stop</div><div className="text-neutral-200">{trailing ? `${(trailing*100).toFixed(1)}%` : "-"}</div>
    </div>
  )
}