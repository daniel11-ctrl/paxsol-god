"use client"
import { useEffect, useRef, useState } from "react"
import { createChart, LineStyle } from "lightweight-charts"
import { getKlines } from "../lib/api"

export default function Chart({ symbol, levels }: { symbol: string; levels: { entry?: number; stop?: number; tp1?: number } }) {
  const ref = useRef<HTMLDivElement>(null)
  const [candles, setCandles] = useState<{ time: number; open: number; high: number; low: number; close: number }[]>([])
  const [interval, setIntervalStr] = useState("1h")
  const [volumes, setVolumes] = useState<{ time: number; value: number; color?: string }[]>([])
  const [loading, setLoading] = useState(false)
  const [showSMA20, setShowSMA20] = useState(true)
  const [showSMA50, setShowSMA50] = useState(true)
  const [showVolume, setShowVolume] = useState(true)
  useEffect(() => {
    (async () => {
      setLoading(true)
      try {
        const data = await getKlines(symbol, interval, 300)
        const mapped = data.candles.map(c => ({ time: c.time, open: c.open, high: c.high, low: c.low, close: c.close }))
        setCandles(mapped)
        setVolumes(data.candles.map(c => ({ time: c.time, value: c.volume, color: c.close >= c.open ? "#22c55e" : "#ef4444" })))
      } catch {
        setCandles([])
        setVolumes([])
      } finally {
        setLoading(false)
      }
    })()
  }, [symbol, interval])
  useEffect(() => {
    if (!ref.current) return
    const chart = createChart(ref.current, { width: ref.current.clientWidth, height: 280, layout: { background: { color: "#0a0a0a" }, textColor: "#e5e5e5" }, grid: { vertLines: { color: "#1f2937" }, horzLines: { color: "#1f2937" } }, rightPriceScale: { borderColor: "#374151" }, timeScale: { borderColor: "#374151" } })
    const series = chart.addCandlestickSeries({ upColor: "#22c55e", downColor: "#ef4444", borderUpColor: "#22c55e", borderDownColor: "#ef4444", wickUpColor: "#22c55e", wickDownColor: "#ef4444" })
    if (candles.length) series.setData(candles as any)
    const addH = (price?: number, color?: string, style?: LineStyle) => { if (!price) return; series.createPriceLine({ price, color: color || "#94a3b8", lineStyle: style || LineStyle.Solid, axisLabelVisible: true, title: "" }) }
    addH(levels.entry, "#a3e635")
    addH(levels.stop, "#fb7185", LineStyle.Dashed)
    addH(levels.tp1, "#fbbf24")
    const makeSMA = (period: number) => {
      const out: { time: number; value: number }[] = []
      let sum = 0
      for (let i = 0; i < candles.length; i++) {
        sum += candles[i].close
        if (i >= period) sum -= candles[i - period].close
        if (i >= period - 1) out.push({ time: candles[i].time, value: sum / period })
      }
      return out
    }
    if (showSMA20 && candles.length) {
      const sma20 = chart.addLineSeries({ color: "#60a5fa", lineWidth: 2 })
      sma20.setData(makeSMA(20) as any)
    }
    if (showSMA50 && candles.length) {
      const sma50 = chart.addLineSeries({ color: "#a78bfa", lineWidth: 2 })
      sma50.setData(makeSMA(50) as any)
    }
    if (showVolume && volumes.length) {
      const vol = chart.addHistogramSeries({ priceFormat: { type: "volume" }, color: "#3b82f6", priceScaleId: "left" })
      vol.setData(volumes as any)
    }
    const onResize = () => chart.applyOptions({ width: ref.current!.clientWidth })
    window.addEventListener("resize", onResize)
    return () => { window.removeEventListener("resize", onResize); chart.remove() }
  }, [candles, levels, showSMA20, showSMA50, showVolume])
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-3">
      <div className="flex items-center gap-2 mb-2">
        {(["1h","4h","1d"] as const).map((i) => (
          <button key={i} onClick={() => setIntervalStr(i)} className={`text-xs px-2 py-1 rounded border ${interval===i?"bg-white/10 border-neutral-600":"bg-neutral-900 border-neutral-800"}`}>{i}</button>
        ))}
        <div className="mx-2 h-5 w-px bg-neutral-800" />
        <label className="flex items-center gap-1 text-xs text-neutral-300"><input type="checkbox" checked={showSMA20} onChange={e=>setShowSMA20(e.target.checked)} />SMA20</label>
        <label className="flex items-center gap-1 text-xs text-neutral-300"><input type="checkbox" checked={showSMA50} onChange={e=>setShowSMA50(e.target.checked)} />SMA50</label>
        <label className="flex items-center gap-1 text-xs text-neutral-300"><input type="checkbox" checked={showVolume} onChange={e=>setShowVolume(e.target.checked)} />Volume</label>
      </div>
      {loading && (<div className="w-full h-[260px] rounded-lg border border-neutral-800 bg-neutral-900/60 animate-pulse" />)}
      {!loading && (<div ref={ref} className="w-full rounded-lg border border-neutral-800 bg-neutral-900/60" />)}
    </div>
  )
}