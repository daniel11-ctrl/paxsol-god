"use client"
import { useEffect, useState } from "react"
import { getSettings } from "../lib/api"

export default function GuardrailBanner() {
  const [paused, setPaused] = useState(false)
  useEffect(() => { (async () => { try { const s = await getSettings(); setPaused(s.preferences?.trading_enabled === false) } catch {} })() }, [])
  if (!paused) return null
  return (
    <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm">
      <div className="font-medium">Trading auto-paused by guardrails</div>
      <div className="text-neutral-300">Review your recent performance and preferences in Settings, then toggle Trading back On.</div>
      <div className="mt-2"><a href="/settings" className="text-red-300 underline">Open Settings</a></div>
    </div>
  )
}