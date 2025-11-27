'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import {
  ArrowLeft, Bot, Play, Square, TrendingUp, Shield, Activity,
  Zap, Settings, BarChart3, DollarSign, Target, AlertCircle
} from 'lucide-react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { getSignal } from '../../../lib/api';
import { useToast } from '../../../store/toast';
import BotConfigPanel from '../../../components/BotConfigPanel';
import TradingViewChart from '../../../components/TradingViewChart';

export default function SignalDetailPage({ params }: { params: { id: string } }) {
  const [signal, setSignal] = useState<any | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'chart' | 'bot' | 'analysis'>('chart');
  const [botRunning, setBotRunning] = useState(false);

  // Bot Configuration State
  const [botConfig, setBotConfig] = useState({
    strategy: 'pairs_trading',
    trading_enabled: false,
    sandbox_mode: true,
    z_score_entry: 2.0,
    z_score_exit: 0.5,
    use_adaptive_threshold: true,
    max_positions: 3,
    max_capital_per_pair: 1000,
    stop_multiplier: 1,
    trailing_stop_pct: 0.05,
    min_confidence: 40,
    check_interval: 5
  });

  // Real-time price data
  const [livePrice, setLivePrice] = useState<number | null>(null);
  const [priceChange24h, setPriceChange24h] = useState<number>(0);

  const toast = useToast();

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const data = await getSignal(params.id);
        setSignal(data);

        // Connect to Binance WebSocket for live price
        if (data?.symbol) {
          connectToLivePrice(data.symbol);
        }
      } catch {
        toast.push('Failed to load signal', 'error');
      } finally {
        setLoading(false);
      }
    })();
  }, [params.id, toast]);

  const connectToLivePrice = (symbol: string) => {
    const ws = new WebSocket(`wss://stream.binance.com:9443/ws/${symbol.toLowerCase()}@ticker`);

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setLivePrice(parseFloat(data.c)); // Current price
      setPriceChange24h(parseFloat(data.P)); // 24h price change percentage
    };

    return () => ws.close();
  };

  const handleDeployBot = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/bot/bots/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: `${signal?.symbol}_${botConfig.strategy}_bot`,
          ...botConfig,
          pairs: [[signal?.symbol || 'BTCUSDT', 'ETHUSDT']]
        })
      });

      const data = await response.json();

      if (data.status === 'success') {
        setBotRunning(true);
        toast.push(`Bot deployed for ${signal?.symbol}!`, 'success');
      } else {
        toast.push('Bot deployment failed', 'error');
      }
    } catch (error) {
      console.error('Error deploying bot:', error);
      toast.push('Bot deployment failed', 'error');
    }
  };

  const handleStopBot = async () => {
    // TODO: Implement stop bot logic
    setBotRunning(false);
    toast.push('Bot stopped', 'success');
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-64 rounded-xl bg-white/5 border border-white/10 animate-pulse" />
        <div className="h-96 rounded-xl bg-white/5 border border-white/10 animate-pulse" />
      </div>
    );
  }

  if (!signal) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground">Signal not found</p>
      </div>
    );
  }

  const isBuy = signal.signal_type === 'BUY';

  return (
    <div className="space-y-6 pb-20">
      {/* Header */}
      <div className="flex items-center justify-between">
        <Link
          href="/signals"
          className="flex items-center gap-2 text-sm text-muted-foreground hover:text-white transition-colors"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Signals
        </Link>
        <Badge variant={isBuy ? 'buy' : 'sell'} className="text-xs">
          {signal.signal_type} SIGNAL
        </Badge>
      </div>

      {/* Main Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Chart & Analysis */}
        <div className="lg:col-span-2 space-y-6">
          {/* Live Price Card */}
          <Card className="p-6 bg-gradient-to-br from-primary/10 to-background border-primary/20">
            <div className="flex items-start justify-between">
              <div>
                <h1 className="text-4xl font-bold mb-2">{signal.symbol}</h1>
                {livePrice && (
                  <div className="flex items-baseline gap-3">
                    <span className="text-3xl font-semibold">${livePrice.toFixed(2)}</span>
                    <span className={`text-lg font-medium ${priceChange24h >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                      {priceChange24h >= 0 ? '+' : ''}{priceChange24h.toFixed(2)}%
                    </span>
                  </div>
                )}
              </div>
              <div className="text-right">
                <div className="text-xs text-muted-foreground mb-1">Confidence</div>
                <div className="text-2xl font-bold text-primary">{Math.round(signal.confidence)}%</div>
              </div>
            </div>
          </Card>

          {/* Tab Navigation */}
          <div className="flex gap-2 border-b border-white/10">
            {[
              { id: 'chart', label: 'Chart', icon: BarChart3 },
              { id: 'bot', label: 'Bot Config', icon: Bot },
              { id: 'analysis', label: 'Analysis', icon: Activity }
            ].map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`flex items-center gap-2 px-4 py-3 border-b-2 transition-colors ${activeTab === tab.id
                    ? 'border-primary text-primary'
                    : 'border-transparent text-muted-foreground hover:text-white'
                    }`}
                >
                  <Icon className="h-4 w-4" />
                  {tab.label}
                </button>
              );
            })}
          </div>

          {/* Tab Content */}
          {activeTab === 'chart' && (
            <Card className="p-0 overflow-hidden">
              <div className="bg-gradient-to-br from-neutral-900 to-neutral-800 p-4">
                <h3 className="text-lg font-semibold mb-2">Advanced Chart</h3>
                <p className="text-sm text-muted-foreground">Real-time data from Binance</p>
              </div>
              {/* TradingView Chart with Live Data */}
              <TradingViewChart
                symbol={`BINANCE:${signal.symbol}`}
                interval="60"
                height={500}
                theme="dark"
              />
            </Card>
          )}

          {activeTab === 'bot' && (
            <BotConfigPanel
              signal={signal}
              onDeploy={handleDeployBot}
              botRunning={botRunning}
            />
          )}

          {activeTab === 'analysis' && (
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">AI Analysis</h3>
              {signal.reasoning ? (
                <div className="prose prose-invert max-w-none">
                  <p className="text-sm text-muted-foreground whitespace-pre-wrap">{signal.reasoning}</p>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No analysis available</p>
              )}
            </Card>
          )}
        </div>

        {/* Right Column - Signal Details & Actions */}
        <div className="space-y-6">
          {/* Key Metrics */}
          <Card className="p-6">
            <h3 className="text-sm font-medium text-muted-foreground mb-4">Key Metrics</h3>
            <div className="space-y-4">
              <MetricRow icon={<Target className="h-4 w-4" />} label="Entry Price" value={`$${signal.entry_price?.toFixed(2) || 'N/A'}`} />
              <MetricRow icon={<Shield className="h-4 w-4" />} label="Stop Loss" value={`$${signal.stop_loss?.toFixed(2) || 'N/A'}`} />
              <MetricRow icon={<TrendingUp className="h-4 w-4" />} label="Take Profit" value={`$${signal.take_profit?.[0]?.price?.toFixed(2) || 'N/A'}`} />
              <MetricRow icon={<Activity className="h-4 w-4" />} label="Risk Score" value={signal.risk_score || 'N/A'} />
            </div>
          </Card>

          {/* Quick Actions */}
          <Card className="p-6">
            <h3 className="text-sm font-medium text-muted-foreground mb-4">Quick Actions</h3>
            <div className="space-y-3">
              <Button variant="secondary" className="w-full justify-start">
                <DollarSign className="mr-2 h-4 w-4" />
                Paper Trade
              </Button>
              <Button variant="secondary" className="w-full justify-start">
                <Settings className="mr-2 h-4 w-4" />
                Optimize Settings
              </Button>
              <Button variant="secondary" className="w-full justify-start">
                <Zap className="mr-2 h-4 w-4" />
                Copy to Clipboard
              </Button>
            </div>
          </Card>

          {/* Bot Status */}
          {botRunning && (
            <Card className="p-6 bg-green-500/10 border-green-500/30">
              <div className="flex items-start gap-3">
                <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse mt-1.5" />
                <div>
                  <h3 className="text-sm font-semibold text-green-500 mb-1">Bot Active</h3>
                  <p className="text-xs text-muted-foreground">
                    Monitoring {signal.symbol} for trading opportunities
                  </p>
                </div>
              </div>
            </Card>
          )}

          {/* Warning */}
          {botConfig.trading_enabled && !botConfig.sandbox_mode && (
            <Card className="p-4 bg-yellow-500/10 border-yellow-500/30">
              <div className="flex gap-2">
                <AlertCircle className="h-4 w-4 text-yellow-500 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-xs font-medium text-yellow-500">Live Trading Enabled</p>
                  <p className="text-xs text-muted-foreground mt-1">
                    Bot will execute real trades. Ensure you have reviewed all settings.
                  </p>
                </div>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div >
  );
}

function MetricRow({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        {icon}
        {label}
      </div>
      <div className="text-sm font-medium">{value}</div>
    </div>
  );
}