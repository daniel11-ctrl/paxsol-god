"use client"
import { useEffect, useState } from "react"

export default function OnboardingBanner() {
  const [show, setShow] = useState(false)
  useEffect(() => {
    const done = localStorage.getItem("onboarded")
    setShow(!done)
  }, [])
  if (!show) return null
  return (
    <div className="rounded-xl border border-blue-500/30 bg-blue-500/10 p-4">
      <div className="text-sm font-medium mb-2">Welcome — get set up in 3 steps</div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-sm">
        <a href="/settings" className="rounded-md border border-neutral-700 bg-white/5 px-3 py-2 hover:bg-white/10">1. Configure integrations</a>
        <a href="/signals" className="rounded-md border border-neutral-700 bg-white/5 px-3 py-2 hover:bg-white/10">2. Generate or review signals</a>
        <a href="/dashboard" className="rounded-md border border-neutral-700 bg-white/5 px-3 py-2 hover:bg-white/10">3. Start the bot</a>
      </div>
      <div className="mt-3">
        <button onClick={() => { localStorage.setItem("onboarded", "1"); setShow(false) }} className="text-xs rounded-md bg-white/10 hover:bg-white/20 border border-neutral-700 px-2 py-1">Dismiss</button>
      </div>
    </div>
  )
}