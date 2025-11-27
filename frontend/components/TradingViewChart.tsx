"use client"
import { useEffect, useRef } from 'react'

interface TradingViewChartProps {
  symbol?: string
  interval?: string
  height?: number
  theme?: 'light' | 'dark'
}

export default function TradingViewChart({
  symbol = 'BINANCE:BTCUSDT',
  interval = '60',
  height = 500,
  theme = 'dark'
}: TradingViewChartProps) {
  const container = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!container.current) return

    const script = document.createElement('script')
    script.src = 'https://s3.tradingview.com/tv.js'
    script.async = true
    script.onload = () => {
      if (typeof (window as any).TradingView !== 'undefined') {
        new (window as any).TradingView.widget({
          autosize: true,
          symbol: symbol,
          interval: interval,
          timezone: 'Etc/UTC',
          theme: theme,
          style: '1',
          locale: 'en',
          toolbar_bg: theme === 'dark' ? '#1E222D' : '#f1f3f6',
          enable_publishing: false,
          allow_symbol_change: true,
          container_id: container.current?.id || 'tradingview_chart',
          studies: [
            'RSI@tv-basicstudies',
            'MASimple@tv-basicstudies',
            'MACD@tv-basicstudies'
          ],
          disabled_features: ['use_localstorage_for_settings'],
          enabled_features: ['study_templates'],
          overrides: {
            'mainSeriesProperties.candleStyle.upColor': '#00C087',
            'mainSeriesProperties.candleStyle.downColor': '#EF4444',
            'mainSeriesProperties.candleStyle.borderUpColor': '#00C087',
            'mainSeriesProperties.candleStyle.borderDownColor': '#EF4444',
            'mainSeriesProperties.candleStyle.wickUpColor': '#00C087',
            'mainSeriesProperties.candleStyle.wickDownColor': '#EF4444',
          }
        })
      }
    }
    document.head.appendChild(script)

    return () => {
      if (script.parentNode) {
        script.parentNode.removeChild(script)
      }
    }
  }, [symbol, interval, theme])

  return (
    <div
      id="tradingview_chart"
      ref={container}
      style={{ height: `${height}px`, width: '100%' }}
      className="rounded-lg overflow-hidden border border-white/10"
    />
  )
}