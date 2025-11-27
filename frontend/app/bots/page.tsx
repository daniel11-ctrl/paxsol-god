"use client"
import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Activity, Settings, Power, BarChart2, Plus } from 'lucide-react';
import { getActiveBots, stopBotById } from '@/lib/api';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useToast } from '@/store/toast';

export default function BotsPage() {
    const [bots, setBots] = useState<Record<string, any>>({});
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState<'all' | 'running' | 'stopped'>('all');
    const router = useRouter();
    const toast = useToast();

    const handleStopBot = async (botId: string, e: React.MouseEvent) => {
        e.stopPropagation();
        try {
            await stopBotById(botId);
            toast.push('Bot stopped successfully', 'success');
            // Refresh bots list
            const data = await getActiveBots();
            setBots(data.bots || {});
        } catch (error) {
            console.error('Error stopping bot:', error);
            toast.push('Failed to stop bot', 'error');
        }
    };

    useEffect(() => {
        const fetchBots = async () => {
            try {
                const data = await getActiveBots();
                setBots(data.bots || {});
            } catch (error) {
                console.error('Error fetching bots:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchBots();
        const interval = setInterval(fetchBots, 5000);
        return () => clearInterval(interval);
    }, []);

    const filteredBots = Object.entries(bots).filter(([_, bot]: [string, any]) => {
        if (filter === 'all') return true;
        if (filter === 'running') return bot.running;
        if (filter === 'stopped') return !bot.running;
        return true;
    });

    if (loading) {
        return (
            <div className="space-y-6">
                <div className="animate-pulse h-20 bg-white/5 rounded-xl" />
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {[1, 2, 3, 4, 5, 6].map(i => (
                        <div key={i} className="animate-pulse h-64 bg-white/5 rounded-xl" />
                    ))}
                </div>
            </div>
        );
    }

    return (
        <div className="space-y-6 pb-20">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold text-white text-glow">Trading Bots</h1>
                    <p className="text-muted-foreground mt-1">Manage your automated trading strategies</p>
                </div>
                <Button onClick={() => router.push('/signals')} className="bg-primary hover:bg-primary/90">
                    <Plus className="mr-2 h-4 w-4" />
                    Create New Bot
                </Button>
            </div>

            {/* Filter Bar */}
            <div className="flex items-center gap-4">
                <div className="flex bg-secondary/50 rounded-lg p-1 border border-white/5">
                    <button
                        onClick={() => setFilter('all')}
                        className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${filter === 'all' ? 'bg-primary text-white shadow-lg' : 'text-muted-foreground hover:text-white'
                            }`}
                    >
                        All ({Object.keys(bots).length})
                    </button>
                    <button
                        onClick={() => setFilter('running')}
                        className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${filter === 'running' ? 'bg-green-500 text-white shadow-lg' : 'text-muted-foreground hover:text-white'
                            }`}
                    >
                        Running
                    </button>
                    <button
                        onClick={() => setFilter('stopped')}
                        className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${filter === 'stopped' ? 'bg-red-500 text-white shadow-lg' : 'text-muted-foreground hover:text-white'
                            }`}
                    >
                        Stopped
                    </button>
                </div>
            </div>

            {/* Bots Grid */}
            {filteredBots.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-20 rounded-2xl border border-dashed border-white/10 bg-secondary/30">
                    <div className="h-16 w-16 rounded-full bg-secondary/50 flex items-center justify-center mb-4">
                        <Activity className="h-8 w-8 text-muted-foreground" />
                    </div>
                    <h3 className="text-lg font-medium text-muted-foreground">No bots found</h3>
                    <p className="text-muted-foreground/60 text-sm mt-1 mb-6">
                        {filter === 'all' ? 'Deploy your first bot from signals' : `No ${filter} bots`}
                    </p>
                    <Button variant="glass" onClick={() => router.push('/signals')}>
                        <Plus className="mr-2 h-4 w-4" />
                        Create Bot
                    </Button>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {filteredBots.map(([botId, bot]: [string, any]) => (
                        <Card
                            key={botId}
                            className="bg-[#1E222D] border-[#2A2E39] hover:border-primary/30 transition-all group cursor-pointer"
                            onClick={() => router.push(`/bots/${botId}`)}
                        >
                            <CardHeader className="pb-3">
                                <div className="flex justify-between items-start">
                                    <div className="flex-1">
                                        <h3 className="font-bold text-white mb-1 group-hover:text-primary transition-colors">
                                            {botId.split('_').slice(1).join(' ')}
                                        </h3>
                                        <p className="text-xs text-gray-400">
                                            Strategy: {bot.strategy || 'Unknown'}
                                        </p>
                                    </div>
                                    <div className="flex gap-2">
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                // TODO: Open settings modal
                                            }}
                                            className="p-2 rounded-full hover:bg-white/5 text-gray-400 hover:text-white transition-colors"
                                        >
                                            <Settings className="w-4 h-4" />
                                        </button>
                                        <button
                                            onClick={(e) => handleStopBot(botId, e)}
                                            className="p-2 rounded-full hover:bg-red-500/10 text-red-400 hover:text-red-300 transition-colors"
                                        >
                                            <Power className="w-4 h-4" />
                                        </button>
                                    </div>
                                </div>

                                <div className="mt-2">
                                    <Badge variant="outline" className="bg-green-500/10 text-green-400 border-green-500/20">
                                        <div className="flex items-center gap-1.5">
                                            <div className="h-1.5 w-1.5 rounded-full bg-green-500 animate-pulse" />
                                            Running
                                        </div>
                                    </Badge>
                                </div>
                            </CardHeader>

                            <CardContent className="space-y-4">
                                {/* Performance Metrics */}
                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <p className="text-xs text-gray-500 mb-1">Total P&L</p>
                                        <p className={`text-lg font-bold font-mono ${(bot.total_pnl || 0) >= 0 ? 'text-[#00C087]' : 'text-[#EF4444]'
                                            }`}>
                                            ${(bot.total_pnl || 0).toFixed(2)}
                                        </p>
                                    </div>
                                    <div>
                                        <p className="text-xs text-gray-500 mb-1">Win Rate</p>
                                        <p className="text-lg font-bold text-white">
                                            {bot.win_rate ? (bot.win_rate * 100).toFixed(1) : '0.0'}%
                                        </p>
                                    </div>
                                </div>

                                <div className="grid grid-cols-2 gap-4 text-xs">
                                    <div>
                                        <p className="text-gray-500 mb-0.5">Sharpe Ratio</p>
                                        <p className="font-mono text-white">{(bot.sharpe_ratio || 0).toFixed(2)}</p>
                                    </div>
                                    <div>
                                        <p className="text-gray-500 mb-0.5">Max DD</p>
                                        <p className="font-mono text-red-400">{(bot.max_drawdown || 0).toFixed(2)}%</p>
                                    </div>
                                </div>

                                {/* Actions */}
                                <div className="pt-2 flex gap-2">
                                    <Button
                                        variant="outline"
                                        size="sm"
                                        className="flex-1 bg-primary/10 hover:bg-primary/20 text-primary border-primary/20"
                                        onClick={(e) => {
                                            e.stopPropagation();
                                            router.push(`/bots/${botId}`);
                                        }}
                                    >
                                        <BarChart2 className="mr-1.5 h-3.5 w-3.5" />
                                        View Details
                                    </Button>
                                </div>
                            </CardContent>
                        </Card>
                    ))}
                </div>
            )}
        </div>
    );
}
