"use client"
import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { TrendingUp, TrendingDown, Activity, Zap, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { getActiveBots, getSignals } from '@/lib/api';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

export default function DashboardPage() {
  const [bots, setBots] = useState<Record<string, any>>({});
  const [signals, setSignals] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [botsData, signalsData] = await Promise.all([
          getActiveBots(),
          getSignals(5)
        ]);
        setBots(botsData.bots || {});
        setSignals(signalsData || []);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, []);

  // Calculate portfolio stats
  const portfolioStats = Object.values(bots).reduce((acc: any, bot: any) => {
    acc.totalPnl += bot.total_pnl || 0;
    acc.totalTrades += bot.total_trades || 0;
    acc.winningTrades += bot.winning_trades || 0;
    return acc;
  }, { totalPnl: 0, totalTrades: 0, winningTrades: 0 });

  const winRate = portfolioStats.totalTrades > 0
    ? (portfolioStats.winningTrades / portfolioStats.totalTrades) * 100
    : 0;

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="animate-pulse h-40 bg-white/5 rounded-xl" />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[1, 2, 3].map(i => <div key={i} className="animate-pulse h-60 bg-white/5 rounded-xl" />)}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 pb-20">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white text-glow">Dashboard</h1>
          <p className="text-muted-foreground mt-1">Your trading overview</p>
        </div>
        <Button onClick={() => router.push('/signals')} className="bg-primary hover:bg-primary/90">
          <Zap className="mr-2 h-4 w-4" />
          View Signals
        </Button>
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Left Column - Portfolio Summary */}
        <div className="space-y-6">
          <Card className="bg-[#1E222D] border-[#2A2E39]">
            <CardHeader>
              <CardTitle className="text-white">Portfolio Summary</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <p className="text-sm text-gray-400 mb-1">Total P&L</p>
                <p className={`text-3xl font-bold font-mono ${portfolioStats.totalPnl >= 0 ? 'text-[#00C087]' : 'text-[#EF4444]'}`}>
                  ${portfolioStats.totalPnl.toFixed(2)}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-400 mb-1">Active Bots</p>
                  <p className="text-2xl font-bold text-white">{Object.keys(bots).length}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-400 mb-1">Win Rate</p>
                  <p className="text-2xl font-bold text-white">{winRate.toFixed(1)}%</p>
                </div>
              </div>

              <div className="pt-4 space-y-2">
                <Button className="w-full" onClick={() => router.push('/signals')}>
                  Deploy New Bot
                </Button>
                <Button variant="outline" className="w-full" onClick={() => router.push('/bots')}>
                  View All Bots
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Center Column - Market Overview */}
        <div className="space-y-6">
          <Card className="bg-[#1E222D] border-[#2A2E39]">
            <CardHeader>
              <CardTitle className="text-white">Recent Signals</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {signals.slice(0, 5).map((signal) => (
                <Link
                  key={signal.id}
                  href={`/signals/${signal.id}`}
                  className="block p-3 rounded-lg bg-secondary/30 hover:bg-secondary/50 transition-colors border border-white/5"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      {signal.signal_type === 'BUY' ? (
                        <ArrowUpRight className="w-4 h-4 text-[#00C087]" />
                      ) : (
                        <ArrowDownRight className="w-4 h-4 text-[#EF4444]" />
                      )}
                      <span className="font-medium text-white">{signal.symbol}</span>
                    </div>
                    <Badge variant={signal.signal_type === 'BUY' ? 'buy' : 'sell'}>
                      {signal.signal_type}
                    </Badge>
                  </div>
                  <div className="flex items-center justify-between mt-2 text-xs text-gray-400">
                    <span>Confidence: {signal.confidence}%</span>
                    <span>{new Date(signal.created_at).toLocaleTimeString()}</span>
                  </div>
                </Link>
              ))}

              {signals.length === 0 && (
                <div className="text-center py-8 text-gray-400">
                  <Activity className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  <p className="text-sm">No recent signals</p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right Column - Active Bots */}
        <div className="space-y-6">
          <Card className="bg-[#1E222D] border-[#2A2E39]">
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="text-white">Active Bots</CardTitle>
                <Link href="/bots" className="text-sm text-primary hover:underline">
                  View All
                </Link>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {Object.entries(bots).slice(0, 5).map(([botId, bot]: [string, any]) => (
                <Link
                  key={botId}
                  href={`/bots/${botId}`}
                  className="block p-3 rounded-lg bg-secondary/30 hover:bg-secondary/50 transition-colors border border-white/5"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium text-white text-sm">
                      {botId.split('_').slice(1).join(' ')}
                    </span>
                    <div className="flex items-center gap-1">
                      <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
                      <span className="text-xs text-green-400">Running</span>
                    </div>
                  </div>
                  <div className="flex items-center justify-between text-xs">
                    <span className={`font-mono font-bold ${bot.total_pnl >= 0 ? 'text-[#00C087]' : 'text-[#EF4444]'}`}>
                      ${bot.total_pnl?.toFixed(2) || '0.00'}
                    </span>
                    <span className="text-gray-400">
                      {bot.win_rate ? (bot.win_rate * 100).toFixed(0) : 0}% WR
                    </span>
                  </div>
                </Link>
              ))}

              {Object.keys(bots).length === 0 && (
                <div className="text-center py-8 text-gray-400">
                  <Activity className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  <p className="text-sm">No active bots</p>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="mt-2"
                    onClick={() => router.push('/signals')}
                  >
                    Deploy Your First Bot
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}