"use client"
import { useAuth } from "../store/auth"
import { usePathname } from "next/navigation"
import Link from "next/link"
import { useEffect, useState } from "react"
import { botStatus, startBot, stopBot, getSettings, updateSettings } from "../lib/api"
import { useToast } from "../store/toast"
import { Button } from "./ui/button"
import { Badge } from "./ui/badge"
import { Play, Square, Power, LogOut, LogIn } from "lucide-react"

export default function SiteHeader() {
  const { token, setToken } = useAuth()
  const pathname = usePathname()
  const [botRunning, setBotRunning] = useState(false)
  const [tradingEnabled, setTradingEnabled] = useState(true)
  const toast = useToast()

  const navItems = [
    { href: "/dashboard", label: "Dashboard" },
    { href: "/signals", label: "Signals" },
    { href: "/bots", label: "Bots" },
    { href: "/settings", label: "Settings" },
  ]

  useEffect(() => { (async () => { try { const s = await botStatus(); setBotRunning(!!s.running) } catch { } })() }, [])
  useEffect(() => { (async () => { try { const s = await getSettings(); setTradingEnabled(!!s.preferences?.trading_enabled) } catch { } })() }, [])

  const toggleBot = async () => {
    try {
      if (botRunning) {
        await stopBot()
        setBotRunning(false)
        toast.push("Bot stopped", "success")
      } else {
        await startBot(["BTCUSDT"], "momentum", 60, true)
        setBotRunning(true)
        toast.push("Bot started", "success")
      }
    } catch {
      toast.push("Bot action failed (sign in?)", "error")
    }
  }

  const toggleTrading = async () => {
    try {
      const s = await getSettings()
      const prefs = { ...(s.preferences || {}), trading_enabled: !tradingEnabled }
      await updateSettings({ preferences: prefs })
      setTradingEnabled(!tradingEnabled)
      toast.push(tradingEnabled ? "Trading Off" : "Trading On", "success")
    } catch {
      toast.push("Toggle failed", "error")
    }
  }

  return (
    <header className="sticky top-0 z-50 border-b border-white/5 bg-background/80 backdrop-blur-md">
      <div className="mx-auto max-w-7xl px-4 h-16 flex items-center justify-between">
        <div className="flex items-center gap-8">
          <div className="font-bold text-xl tracking-tight text-glow-primary text-white">
            Crypto Signals
          </div>

          <nav className="hidden md:flex items-center gap-1">
            {navItems.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-all ${pathname === item.href
                  ? "bg-white/10 text-white shadow-inner"
                  : "text-muted-foreground hover:text-white hover:bg-white/5"
                  }`}
              >
                {item.label}
              </Link>
            ))}
          </nav>
        </div>

        <div className="flex items-center gap-4">
          <div className="hidden md:flex items-center gap-3 pr-4 border-r border-white/10">
            {/* Bot Status */}
            <div className="flex items-center gap-2">
              <Badge variant={botRunning ? "buy" : "neutral"} className="h-7">
                {botRunning ? "BOT ACTIVE" : "BOT IDLE"}
              </Badge>
              <Button
                size="icon"
                variant={botRunning ? "destructive" : "default"}
                className="h-7 w-7"
                onClick={toggleBot}
              >
                {botRunning ? <Square className="h-3 w-3 fill-current" /> : <Play className="h-3 w-3 fill-current" />}
              </Button>
            </div>

            {/* Trading Status */}
            <div className="flex items-center gap-2">
              <span className="text-xs text-muted-foreground font-medium">TRADING</span>
              <Button
                size="sm"
                variant={tradingEnabled ? "buy" : "secondary"}
                className={`h-7 px-2 text-xs ${tradingEnabled ? "" : "text-muted-foreground"}`}
                onClick={toggleTrading}
              >
                <Power className="mr-1.5 h-3 w-3" />
                {tradingEnabled ? "ON" : "OFF"}
              </Button>
            </div>
          </div>

          {token ? (
            <Button variant="ghost" size="sm" onClick={() => setToken(undefined)} className="text-muted-foreground hover:text-red-400">
              <LogOut className="mr-2 h-4 w-4" /> Logout
            </Button>
          ) : (
            <Link href="/login">
              <Button variant="default" size="sm" className="shadow-lg shadow-primary/25">
                <LogIn className="mr-2 h-4 w-4" /> Login
              </Button>
            </Link>
          )}
        </div>
      </div>
    </header>
  )
}