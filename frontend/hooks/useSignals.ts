import { useState, useEffect, useCallback } from 'react'
import { getSignals, generateSignal } from '../lib/api'
import { useToast } from '../store/toast'

export type Signal = {
    id: string
    symbol: string
    signal_type: 'BUY' | 'SELL'
    confidence: number
    risk_score: number
    entry_price: number
    stop_loss: number
    take_profit: number
    created_at: string
    indicators: any
}

export function useSignals() {
    const [signals, setSignals] = useState<Signal[]>([])
    const [loading, setLoading] = useState(true)
    const [limit, setLimit] = useState(50)
    const [symbol, setSymbol] = useState("")
    const [sort, setSort] = useState("created")
    const [autoRefresh, setAutoRefresh] = useState(false)
    const [showType, setShowType] = useState<"all" | "buy" | "sell">("all")

    const toast = useToast()

    const load = useCallback(async () => {
        setLoading(true)
        try {
            const data = await getSignals(limit, symbol || undefined)
            setSignals(data)
        } catch (e) {
            console.error("Failed to load signals", e)
            // Only show toast if we have 0 signals (first load failure) to avoid spamming
            if (signals.length === 0) {
                toast.push("Failed to load signals. Is the backend running?", "error")
            }
        } finally {
            setLoading(false)
        }
    }, [limit, symbol, signals.length]) // Removed toast from deps

    // Initial load
    useEffect(() => {
        load()
    }, [load])

    // WebSocket updates
    useEffect(() => {
        let ws: WebSocket | null = null;
        try {
            const wsUrl = (process.env.NEXT_PUBLIC_WS_URL as string) || "ws://127.0.0.1:8000/ws"
            ws = new WebSocket(wsUrl)

            ws.onmessage = (e) => {
                try {
                    const ev = JSON.parse(e.data)
                    if (ev.type === "signal_created") {
                        load()
                    }
                } catch (err) {
                    console.error("WS parse error", err)
                }
            }
        } catch (err) {
            console.error("WS connection error", err)
        }

        return () => {
            if (ws) {
                try {
                    ws.close()
                } catch (err) {
                    console.error("WS close error", err)
                }
            }
        }
    }, [load])

    // Auto refresh polling
    useEffect(() => {
        if (!autoRefresh) return
        const t = setInterval(load, 30000)
        return () => clearInterval(t)
    }, [autoRefresh, load])

    // Sorting and Filtering
    const sortedSignals = [...signals]
        .filter(s => showType === "all" ? true : showType === "buy" ? s.signal_type === "BUY" : s.signal_type === "SELL")
        .sort((a, b) => {
            if (sort === "confidence") return (b.confidence ?? 0) - (a.confidence ?? 0)
            if (sort === "risk") return (a.risk_score ?? 0) - (b.risk_score ?? 0)
            return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
        })

    const generate = async (s: string, strategy: string) => {
        const symbolToGen = (s || "BTCUSDT").toUpperCase()
        try {
            const created = await generateSignal(symbolToGen, strategy)
            toast.push(`Generated ${created.symbol}`, "success")
            await load()
            return created
        } catch (e) {
            toast.push("Generate failed", "error")
            throw e
        }
    }

    return {
        signals: sortedSignals,
        loading,
        limit,
        setLimit,
        symbol,
        setSymbol,
        sort,
        setSort,
        autoRefresh,
        setAutoRefresh,
        showType,
        setShowType,
        load,
        generate
    }
}
