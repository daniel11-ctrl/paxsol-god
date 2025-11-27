"use client"
import { useEffect, useState } from "react"
import { getSettings, updateSettings } from "../../lib/api"
import { useAuth } from "../../store/auth"
import { useToast } from "../../store/toast"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "../../components/ui/card"
import { Button } from "../../components/ui/button"
import { Input } from "../../components/ui/input"
import { Select } from "../../components/ui/select"
import { Badge } from "../../components/ui/badge"
import { Save, Globe, Database, Sliders, Shield, Activity } from "lucide-react"

export default function SettingsPage() {
  const { token } = useAuth()
  const toast = useToast()
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  // API testing state
  const [apiTesting, setApiTesting] = useState<Record<string, boolean>>({})
  const [apiStatus, setApiStatus] = useState<Record<string, 'idle' | 'success' | 'error'>>({})
  const [apiMessage, setApiMessage] = useState<Record<string, string>>({})

  const [intel, setIntel] = useState<any>({ lunarcrush: { enabled: false, api_key: "" }, santiment: { enabled: false, api_key: "" }, glassnode: { enabled: false, api_key: "" } })
  const [exch, setExch] = useState<any>({ binance: { enabled: false, api_key: "", api_secret: "" }, coinbase: { enabled: false, api_key: "", api_secret: "", passphrase: "" }, kraken: { enabled: false, api_key: "", api_secret: "" } })
  const [prefs, setPrefs] = useState<any>({ default_strategy: "ml", risk: { max_positions: 5, stop_multiplier: 1.0, trailing_stop_pct: 0.05 }, sandbox: true, trading_enabled: true, min_confidence: 40, sentiment_weight: 0 })

  useEffect(() => {
    (async () => {
      setLoading(true)
      try {
        const s = await getSettings()
        setIntel({ ...intel, ...(s.intel_integrations || {}) })
        setExch({ ...exch, ...(s.exchange_integrations || {}) })
        setPrefs({ ...prefs, ...(s.preferences || {}) })
      } catch {
      } finally {
        setLoading(false)
      }
    })()
  }, [])

  const save = async () => {
    setSaving(true)
    try {
      await updateSettings({ intel_integrations: intel, exchange_integrations: exch, preferences: prefs })
      toast.push("Settings saved successfully", "success")
    } catch {
      toast.push("Save failed", "error")
    } finally {
      setSaving(false)
    }
  }

  const testApiConnection = async (key: string) => {
    if (!intel[key]?.api_key) {
      setApiStatus(prev => ({ ...prev, [key]: 'error' }))
      setApiMessage(prev => ({ ...prev, [key]: 'Please enter an API key' }))
      setTimeout(() => {
        setApiStatus(prev => ({ ...prev, [key]: 'idle' }))
        setApiMessage(prev => ({ ...prev, [key]: '' }))
      }, 3000)
      return
    }

    setApiTesting(prev => ({ ...prev, [key]: true }))
    setApiStatus(prev => ({ ...prev, [key]: 'idle' }))
    setApiMessage(prev => ({ ...prev, [key]: '' }))

    try {
      const response = await fetch(`http://localhost:8000/api/v1/sentiment/BTC/${key}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        setApiStatus(prev => ({ ...prev, [key]: 'success' }))
        setApiMessage(prev => ({ ...prev, [key]: '✓ Connected successfully' }))
      } else if (response.status === 400) {
        const error = await response.json()
        setApiStatus(prev => ({ ...prev, [key]: 'error' }))
        setApiMessage(prev => ({ ...prev, [key]: error.detail || 'API key invalid' }))
      } else if (response.status === 404) {
        setApiStatus(prev => ({ ...prev, [key]: 'error' }))
        setApiMessage(prev => ({ ...prev, [key]: 'Data not available' }))
      } else {
        setApiStatus(prev => ({ ...prev, [key]: 'error' }))
        setApiMessage(prev => ({ ...prev, [key]: 'Connection failed' }))
      }
    } catch (err) {
      setApiStatus(prev => ({ ...prev, [key]: 'error' }))
      setApiMessage(prev => ({ ...prev, [key]: 'Connection failed' }))
    } finally {
      setApiTesting(prev => ({ ...prev, [key]: false }))
      setTimeout(() => {
        setApiStatus(prev => ({ ...prev, [key]: 'idle' }))
        setApiMessage(prev => ({ ...prev, [key]: '' }))
      }, 5000)
    }
  }

  const handleApiKeyPress = (e: React.KeyboardEvent, key: string) => {
    if (e.key === 'Enter' && intel[key]?.enabled && intel[key]?.api_key) {
      testApiConnection(key)
    }
  }

  if (!token) return (
    <div className="flex items-center justify-center h-[50vh]">
      <div className="text-muted-foreground">Please sign in to manage settings.</div>
    </div>
  )

  return (
    <div className="space-y-8 pb-20">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white text-glow">Settings</h1>
          <p className="text-muted-foreground mt-1">Manage integrations, risk parameters, and preferences</p>
        </div>
        <Button onClick={save} disabled={saving} className="bg-primary hover:bg-primary/90 shadow-lg shadow-primary/25">
          <Save className="mr-2 h-4 w-4" /> {saving ? "Saving..." : "Save Changes"}
        </Button>
      </div>

      {loading && (
        <div className="space-y-6">
          {[1, 2, 3].map(i => <div key={i} className="h-64 rounded-xl bg-white/5 border border-white/5 animate-pulse" />)}
        </div>
      )}

      {!loading && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column: Integrations */}
          <div className="lg:col-span-2 space-y-8">
            {/* Exchange Integrations */}
            <Card className="bg-card/50 border-white/5 backdrop-blur-sm">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><Globe className="h-5 w-5 text-primary" /> Exchange Integrations</CardTitle>
                <CardDescription>Connect your exchange accounts for trading</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {Object.entries(exch).map(([key, config]: [string, any]) => (
                  <div key={key} className="p-4 rounded-lg border border-white/5 bg-secondary/20">
                    <div className="flex items-center justify-between mb-4">
                      <div className="flex items-center gap-2">
                        <div className="font-medium capitalize text-white">{key}</div>
                        <Badge variant={config.enabled ? "buy" : "secondary"}>{config.enabled ? "Active" : "Inactive"}</Badge>
                      </div>
                      <label className="flex items-center gap-2 text-xs cursor-pointer">
                        <input type="checkbox" checked={config.enabled} onChange={e => setExch({ ...exch, [key]: { ...config, enabled: e.target.checked } })} className="accent-primary" />
                        Enable
                      </label>
                    </div>

                    {config.enabled && (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="space-y-1">
                          <label className="text-xs text-muted-foreground">API Key</label>
                          <Input value={config.api_key} onChange={e => setExch({ ...exch, [key]: { ...config, api_key: e.target.value } })} className="bg-secondary/50 h-9 text-xs" type="password" />
                        </div>
                        <div className="space-y-1">
                          <label className="text-xs text-muted-foreground">API Secret</label>
                          <Input value={config.api_secret} onChange={e => setExch({ ...exch, [key]: { ...config, api_secret: e.target.value } })} className="bg-secondary/50 h-9 text-xs" type="password" />
                        </div>
                        {key === 'coinbase' && (
                          <div className="space-y-1">
                            <label className="text-xs text-muted-foreground">Passphrase</label>
                            <Input value={config.passphrase} onChange={e => setExch({ ...exch, [key]: { ...config, passphrase: e.target.value } })} className="bg-secondary/50 h-9 text-xs" type="password" />
                          </div>
                        )}
                        <div className="space-y-1">
                          <label className="text-xs text-muted-foreground">Mode</label>
                          <Select value={config.mode || "paper"} onChange={e => setExch({ ...exch, [key]: { ...config, mode: e.target.value } })} className="bg-secondary/50 h-9 text-xs">
                            <option value="paper">Paper Trading</option>
                            <option value="live">Live Trading</option>
                          </Select>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </CardContent>
            </Card>

            {/* Intelligence Integrations */}
            <Card className="bg-card/50 border-white/5 backdrop-blur-sm">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><Database className="h-5 w-5 text-primary" /> Market Intelligence</CardTitle>
                <CardDescription>Connect external data sources for better signals</CardDescription>
              </CardHeader>
              <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {[
                  { key: "lunarcrush", label: "LunarCrush", description: "Social sentiment & engagement" },
                  { key: "santiment", label: "Santiment", description: "On-chain metrics" },
                  { key: "glassnode", label: "Glassnode", description: "Blockchain data" },
                ].map(({ key, label, description }) => (
                  <div key={key} className="p-4 rounded-lg border border-white/5 bg-secondary/20">
                    <div className="flex items-center justify-between mb-2">
                      <div>
                        <div className="text-sm font-medium text-white">{label}</div>
                        <div className="text-xs text-muted-foreground">{description}</div>
                      </div>
                      <input
                        type="checkbox"
                        checked={!!intel[key]?.enabled}
                        onChange={e => setIntel({ ...intel, [key]: { ...(intel[key] || {}), enabled: e.target.checked } })}
                        className="accent-primary"
                      />
                    </div>
                    <div className="space-y-2">
                      <div className="relative">
                        <Input
                          value={intel[key]?.api_key || ""}
                          onChange={e => setIntel({ ...intel, [key]: { ...(intel[key] || {}), api_key: e.target.value } })}
                          onKeyPress={e => handleApiKeyPress(e, key)}
                          placeholder="API Key (press Enter to test)"
                          className="bg-secondary/50 h-9 text-xs pr-20"
                          type="password"
                          disabled={!intel[key]?.enabled}
                        />
                        <Button
                          onClick={() => testApiConnection(key)}
                          disabled={!intel[key]?.enabled || !intel[key]?.api_key || apiTesting[key]}
                          className="absolute right-1 top-1 h-7 px-2 text-xs"
                          variant="ghost"
                        >
                          {apiTesting[key] ? (
                            <Activity className="h-3 w-3 animate-spin" />
                          ) : (
                            'Test'
                          )}
                        </Button>
                      </div>
                      {apiMessage[key] && (
                        <div className={`text-xs px-2 py-1 rounded ${apiStatus[key] === 'success' ? 'bg-green-500/10 text-green-400' :
                            apiStatus[key] === 'error' ? 'bg-red-500/10 text-red-400' :
                              'bg-blue-500/10 text-blue-400'
                          }`}>
                          {apiMessage[key]}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          {/* Right Column: Preferences */}
          <div className="space-y-8">
            <Card className="bg-card/50 border-white/5 backdrop-blur-sm">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><Sliders className="h-5 w-5 text-primary" /> Trading Preferences</CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="space-y-2">
                  <label className="text-xs font-medium text-muted-foreground">Default Strategy</label>
                  <Select value={prefs.default_strategy} onChange={e => setPrefs({ ...prefs, default_strategy: e.target.value })} className="bg-secondary/50">
                    <option value="ml">Machine Learning</option>
                    <option value="momentum">Momentum</option>
                    <option value="mean_reversion">Mean Reversion</option>
                  </Select>
                </div>

                <div className="space-y-2">
                  <label className="text-xs font-medium text-muted-foreground">Global Trading</label>
                  <div className={`flex items-center gap-3 p-3 rounded-md border ${prefs.trading_enabled ? "border-green-500/30 bg-green-500/10" : "border-white/10 bg-secondary/20"}`}>
                    <input type="checkbox" checked={!!prefs.trading_enabled} onChange={e => setPrefs({ ...prefs, trading_enabled: e.target.checked })} className="accent-green-500 h-4 w-4" />
                    <span className={`text-sm font-medium ${prefs.trading_enabled ? "text-green-400" : "text-muted-foreground"}`}>
                      {prefs.trading_enabled ? "Trading Enabled" : "Trading Disabled"}
                    </span>
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="text-xs font-medium text-muted-foreground">Sandbox Mode</label>
                  <div className="flex items-center gap-3 p-3 rounded-md border border-white/10 bg-secondary/20">
                    <input type="checkbox" checked={!!prefs.sandbox} onChange={e => setPrefs({ ...prefs, sandbox: e.target.checked })} className="accent-primary h-4 w-4" />
                    <span className="text-sm text-muted-foreground">Simulate trades only</span>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-card/50 border-white/5 backdrop-blur-sm">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><Shield className="h-5 w-5 text-primary" /> Risk Management</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-1">
                    <label className="text-xs text-muted-foreground">Max Positions</label>
                    <Input type="number" value={prefs.risk.max_positions} onChange={e => setPrefs({ ...prefs, risk: { ...prefs.risk, max_positions: Number(e.target.value) } })} className="bg-secondary/50" />
                  </div>
                  <div className="space-y-1">
                    <label className="text-xs text-muted-foreground">Stop Multiplier</label>
                    <Input type="number" step="0.1" value={prefs.risk.stop_multiplier} onChange={e => setPrefs({ ...prefs, risk: { ...prefs.risk, stop_multiplier: Number(e.target.value) } })} className="bg-secondary/50" />
                  </div>
                  <div className="space-y-1">
                    <label className="text-xs text-muted-foreground">Trailing Stop %</label>
                    <Input type="number" step="0.01" value={prefs.risk.trailing_stop_pct} onChange={e => setPrefs({ ...prefs, risk: { ...prefs.risk, trailing_stop_pct: Number(e.target.value) } })} className="bg-secondary/50" />
                  </div>
                  <div className="space-y-1">
                    <label className="text-xs text-muted-foreground">Min Confidence</label>
                    <Input type="number" min={0} max={100} value={prefs.min_confidence} onChange={e => setPrefs({ ...prefs, min_confidence: Number(e.target.value) })} className="bg-secondary/50" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </div>
  )
}