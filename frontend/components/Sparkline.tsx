"use client"
import { useEffect, useState } from "react"
import { getKlines } from "../lib/api"

export default function Sparkline({ symbol, interval = "1h", height = 40, color }: { symbol: string; interval?: string; height?: number; color?: string }) {
  const [points, setPoints] = useState<string>("")
  useEffect(() => {
    (async () => {
      try {
        const data = await getKlines(symbol, interval, 40)
        const closes = data.candles.map(c => c.close)
        const min = Math.min(...closes)
        const max = Math.max(...closes)
        const norm = closes.map((v, i) => {
          const x = (i / (closes.length - 1)) * 100
          const y = max === min ? 50 : 100 - ((v - min) / (max - min)) * 100
          return `${x},${y}`
        })
        setPoints(norm.join(" "))
      } catch {
        setPoints("")
      }
    })()
  }, [symbol, interval])
  return (
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" className={`w-full`} style={{ height }}>
      <polyline
        points={points}
        fill="none"
        stroke={color || "currentColor"}
        strokeWidth="1.5"
        className={!color ? "text-blue-400" : ""}
        vectorEffect="non-scaling-stroke"
      />
    </svg>
  )
}