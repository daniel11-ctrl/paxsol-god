"use client"
import Link from "next/link"
import { useSignals } from "../../hooks/useSignals"
import SignalCard from "../../components/SignalCard"
import Controls from "../../components/Controls"
import { startBot, botStatus, stopBot, openPositionFromSignal, optimizeSymbol, api } from "../../lib/api"
import { useAuth } from "../../store/auth"
import { useToast } from "../../store/toast"
import { useEffect, useState } from "react"
import { Zap, Activity, Play, Square, BarChart2, Database } from "lucide-react"
import { Button } from "../../components/ui/button"
import { Badge } from "../../components/ui/badge"
import BotConfigModal from "../../components/BotConfigModal"
import ActiveBotsList from "../../components/ActiveBotsList"

export default function SignalsPage() {
  const {
    signals, loading, limit, setLimit, symbol, setSymbol,
    sort, setSort, autoRefresh, setAutoRefresh, showType, setShowType,
    generate
  } = useSignals()

  const [botRunning, setBotRunning] = useState(false)
  const [strategy, setStrategy] = useState("ml")
  const [showBotConfig, setShowBotConfig] = useState(false)
  const [selectedSignal, setSelectedSignal] = useState<any>(null)
  const { token, setToken } = useAuth()
  const toast = useToast()

  useEffect(() => {
    const t = localStorage.getItem("token") || undefined;
    setToken(t)
  }, [setToken])

  useEffect(() => {
    (async () => {
      try {
        const s = await botStatus();
        setBotRunning(!!s.running)
      } catch { }
    })()
  }, [])

  const onGenerate = async () => {
    try {
      await generate(symbol, strategy)
    } catch { }
  }

  const onStartBot = async () => {
    const s = (symbol || "BTCUSDT").toUpperCase()
    try {
      await startBot([s], strategy, 60, true);
      setBotRunning(true);
      toast.push("Bot started", "success")
    } catch {
      toast.push("Start bot failed (sign in?)", "error")
    }
  }

  const onStopBot = async () => {
    try {
      await stopBot();
      setBotRunning(false);
      toast.push("Bot stopped", "success")
    } catch {
      toast.push("Stop bot failed", "error")
    }
  }

  const handleDeployBot = (signal: any) => {
    setSelectedSignal(signal);
    setShowBotConfig(true);
  }

  const onDeployBot = async (config: any) => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/bot/bots/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: `${selectedSignal?.symbol}_${config.strategy}_bot`,
          ...config,
          pairs: [[selectedSignal?.symbol || 'BTCUSDT', 'ETHUSDT']]
        })
      });

      const data = await response.json();

      if (data.status === 'success') {
        toast.push(`Bot deployed for ${selectedSignal?.symbol}!`, "success");
      } else {
        toast.push("Bot deployment failed", "error");
      }
    } catch (error) {
      console.error('Error deploying bot:', error);
      toast.push("Bot deployment failed", "error");
    }
  }

  const generateSamples = async () => {
    try {
      const response = await api.post('/api/v1/samples/generate-samples?count=10');
      toast.push(`Generated ${response.data.count} sample signals!`, "success");
      // Refresh signals
      window.location.reload();
    } catch (error) {
      console.error('Error generating samples:', error);
      toast.push("Failed to generate samples", "error");
    }
  }

  return (
    <div className="space-y-8 pb-20">
      {/* Header Section */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white text-glow">Trading Signals</h1>
          <p className="text-muted-foreground mt-1">AI-powered market analysis and execution</p>
        </div>

        <div className="flex items-center gap-3">
          <Button variant="outline" size="sm" onClick={generateSamples} className="border-primary/30 text-primary hover:bg-primary/10">
            <Database className="mr-2 h-4 w-4" /> Generate Samples
          </Button>
          <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full border text-xs font-medium transition-all ${botRunning ? "bg-green-500/10 border-green-500/30 text-green-400 shadow-[0_0_10px_-2px_rgba(34,197,94,0.3)]" : "bg-secondary/50 border-white/10 text-muted-foreground"}`}>
            <div className={`h-2 w-2 rounded-full ${botRunning ? "bg-green-500 animate-pulse" : "bg-neutral-600"}`} />
            {botRunning ? "AUTO-TRADING ACTIVE" : "BOT STOPPED"}
          </div>
          {botRunning ? (
            <Button variant="destructive" size="sm" onClick={onStopBot} className="bg-red-500/10 text-red-400 border border-red-500/30 hover:bg-red-500/20">
              <Square className="mr-2 h-4 w-4 fill-current" /> Stop
            </Button>
          ) : (
            <Button variant="default" size="sm" onClick={onStartBot}>
              <Play className="mr-2 h-4 w-4 fill-current" /> Start Bot
            </Button>
          )}
        </div>
      </div>

      {/* Active Bots Section */}
      <ActiveBotsList />

      {/* Controls Section */}
      <div className="glass rounded-2xl p-1">
        <div className="bg-card/50 rounded-xl p-4">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2 text-sm font-medium text-muted-foreground">
              <BarChart2 className="h-4 w-4 text-primary" />
              Signal Feed
            </div>
            <div className="flex bg-secondary/50 rounded-lg p-1 border border-white/5">
              <button onClick={() => setShowType("all")} className={`px-3 py-1 rounded-md text-xs font-medium transition-all ${showType === "all" ? "bg-primary text-white shadow-lg" : "text-muted-foreground hover:text-white"}`}>All</button>
              <button onClick={() => setShowType("buy")} className={`px-3 py-1 rounded-md text-xs font-medium transition-all ${showType === "buy" ? "bg-buy text-white shadow-lg" : "text-muted-foreground hover:text-white"}`}>Buy</button>
              <button onClick={() => setShowType("sell")} className={`px-3 py-1 rounded-md text-xs font-medium transition-all ${showType === "sell" ? "bg-sell text-white shadow-lg" : "text-muted-foreground hover:text-white"}`}>Sell</button>
            </div>
          </div>
          <Controls symbol={symbol} setSymbol={setSymbol} sort={sort} setSort={setSort} onGenerate={onGenerate} autoRefresh={autoRefresh} setAutoRefresh={setAutoRefresh} onLoadMore={() => setLimit((l) => l + 50)} strategy={strategy} setStrategy={setStrategy} onStartBot={onStartBot} />
        </div>
      </div>

      {/* Stats Bar */}
      <div className="flex items-center gap-4 text-xs text-muted-foreground px-2">
        <div className="flex items-center gap-1.5">
          <div className={`h-1.5 w-1.5 rounded-full ${token ? "bg-green-500" : "bg-yellow-500"}`} />
          {token ? "Connected to Mainnet" : "Guest Mode"}
        </div>
        <div>•</div>
        <div>{signals.length} Signals Loaded</div>
        <div>•</div>
        <div>{strategy.toUpperCase()} Strategy</div>
      </div>

      {/* Grid */}
      {loading && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-[300px] rounded-xl bg-white/5 border border-white/5 animate-pulse" />
          ))}
        </div>
      )}

      {!loading && signals.length === 0 && (
        <div className="flex flex-col items-center justify-center py-20 rounded-2xl border border-dashed border-white/10 bg-secondary/30">
          <div className="h-16 w-16 rounded-full bg-secondary/50 flex items-center justify-center mb-4">
            <Activity className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-medium text-muted-foreground">No signals found</h3>
          <p className="text-muted-foreground/60 text-sm mt-1 mb-6">Generate some signals to get started</p>
          <Button variant="glass" onClick={onGenerate}>
            <Zap className="mr-2 h-4 w-4" /> Generate Sample
          </Button>
        </div>
      )}

      {!loading && signals.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {signals.map((s) => (
            <SignalCard key={s.id} signal={s} onDeployBot={handleDeployBot} />
          ))}
        </div>
      )}

      {/* Floating Action Button */}
      <Button
        size="icon"
        onClick={onGenerate}
        className="fixed bottom-8 right-8 h-14 w-14 rounded-full shadow-[0_0_30px_-5px_rgba(124,58,237,0.5)] hover:scale-110 hover:shadow-[0_0_40px_-5px_rgba(124,58,237,0.7)] transition-all duration-300 z-50"
      >
        <Zap className="h-6 w-6 fill-current" />
      </Button>

      {/* Bot Configuration Modal */}
      {showBotConfig && selectedSignal && (
        <BotConfigModal
          isOpen={showBotConfig}
          onClose={() => setShowBotConfig(false)}
          onDeploy={onDeployBot}
          initialSignal={selectedSignal}
        />)}
    </div>
  )
}