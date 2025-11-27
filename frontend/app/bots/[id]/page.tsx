"use client"
import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft, Play, Square, Settings, Copy, Trash2 } from 'lucide-react';
import { PerformanceDashboard } from '@/components/PerformanceDashboard';

export default function BotDetailPage() {
    const params = useParams();
    const router = useRouter();
    const botId = params.id as string;
    const [activeTab, setActiveTab] = useState<'performance' | 'config' | 'history' | 'logs'>('performance');
    const [bot, setBot] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // TODO: Fetch bot details from API
        // For now, mock data
        setBot({
            id: botId,
            name: botId.split('_').slice(1).join(' '),
            strategy: 'Momentum',
            status: 'running',
            total_pnl: 234.50,
            win_rate: 0.75
        });
        setLoading(false);
    }, [botId]);

    if (loading) {
        return (
            <div className="space-y-6">
                <div className="animate-pulse h-20 bg-white/5 rounded-xl" />
                <div className="animate-pulse h-96 bg-white/5 rounded-xl" />
            </div>
        );
    }

    return (
        <div className="space-y-6 pb-20">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => router.push('/bots')}
                        className="text-gray-400 hover:text-white"
                    >
                        <ArrowLeft className="h-5 w-5" />
                    </Button>
                    <div>
                        <h1 className="text-3xl font-bold text-white">{bot.name}</h1>
                        <div className="flex items-center gap-2 mt-1">
                            <Badge variant="outline" className="bg-green-500/10 text-green-400 border-green-500/20">
                                <div className="flex items-center gap-1.5">
                                    <div className="h-1.5 w-1.5 rounded-full bg-green-500 animate-pulse" />
                                    Running
                                </div>
                            </Badge>
                            <span className="text-sm text-gray-400">Strategy: {bot.strategy}</span>
                        </div>
                    </div>
                </div>

                <div className="flex items-center gap-2">
                    <Button variant="outline" size="sm">
                        <Copy className="mr-2 h-4 w-4" />
                        Clone
                    </Button>
                    <Button variant="outline" size="sm">
                        <Settings className="mr-2 h-4 w-4" />
                        Edit
                    </Button>
                    <Button variant="destructive" size="sm">
                        <Square className="mr-2 h-4 w-4" />
                        Stop
                    </Button>
                </div>
            </div>

            {/* Tabs */}
            <div className="flex bg-secondary/50 rounded-lg p-1 border border-white/5 w-fit">
                <button
                    onClick={() => setActiveTab('performance')}
                    className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${activeTab === 'performance' ? 'bg-primary text-white shadow-lg' : 'text-muted-foreground hover:text-white'
                        }`}
                >
                    Performance
                </button>
                <button
                    onClick={() => setActiveTab('config')}
                    className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${activeTab === 'config' ? 'bg-primary text-white shadow-lg' : 'text-muted-foreground hover:text-white'
                        }`}
                >
                    Configuration
                </button>
                <button
                    onClick={() => setActiveTab('history')}
                    className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${activeTab === 'history' ? 'bg-primary text-white shadow-lg' : 'text-muted-foreground hover:text-white'
                        }`}
                >
                    Trade History
                </button>
                <button
                    onClick={() => setActiveTab('logs')}
                    className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${activeTab === 'logs' ? 'bg-primary text-white shadow-lg' : 'text-muted-foreground hover:text-white'
                        }`}
                >
                    Logs
                </button>
            </div>

            {/* Tab Content */}
            {activeTab === 'performance' && (
                <PerformanceDashboard botId={botId} />
            )}

            {activeTab === 'config' && (
                <Card className="bg-[#1E222D] border-[#2A2E39]">
                    <CardHeader>
                        <CardTitle className="text-white">Bot Configuration</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-6">
                            <div className="grid grid-cols-2 gap-6">
                                <div>
                                    <label className="text-sm text-gray-400 mb-2 block">Strategy</label>
                                    <input
                                        type="text"
                                        value={bot.strategy}
                                        disabled
                                        className="w-full px-4 py-2 rounded-lg bg-secondary/50 border border-white/5 text-white"
                                    />
                                </div>
                                <div>
                                    <label className="text-sm text-gray-400 mb-2 block">Max Positions</label>
                                    <input
                                        type="number"
                                        defaultValue={3}
                                        className="w-full px-4 py-2 rounded-lg bg-secondary/50 border border-white/5 text-white"
                                    />
                                </div>
                            </div>

                            <div className="pt-4 border-t border-white/5">
                                <h3 className="text-white font-medium mb-4">Risk Management</h3>
                                <div className="grid grid-cols-2 gap-6">
                                    <div>
                                        <label className="text-sm text-gray-400 mb-2 block">Stop Loss %</label>
                                        <input
                                            type="number"
                                            defaultValue={2.0}
                                            step={0.1}
                                            className="w-full px-4 py-2 rounded-lg bg-secondary/50 border border-white/5 text-white"
                                        />
                                    </div>
                                    <div>
                                        <label className="text-sm text-gray-400 mb-2 block">Take Profit %</label>
                                        <input
                                            type="number"
                                            defaultValue={5.0}
                                            step={0.1}
                                            className="w-full px-4 py-2 rounded-lg bg-secondary/50 border border-white/5 text-white"
                                        />
                                    </div>
                                </div>
                            </div>

                            <div className="flex justify-end gap-2 pt-4">
                                <Button variant="outline">Cancel</Button>
                                <Button>Save Changes</Button>
                            </div>
                        </div>
                    </CardContent>
                </Card>
            )}

            {activeTab === 'history' && (
                <Card className="bg-[#1E222D] border-[#2A2E39]">
                    <CardHeader>
                        <CardTitle className="text-white">Trade History</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-center py-12 text-gray-400">
                            <p>No trades yet</p>
                        </div>
                    </CardContent>
                </Card>
            )}

            {activeTab === 'logs' && (
                <Card className="bg-[#1E222D] border-[#2A2E39]">
                    <CardHeader>
                        <CardTitle className="text-white">Activity Logs</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-2 font-mono text-xs">
                            <div className="p-2 rounded bg-secondary/30 text-gray-300">
                                [2024-11-24 13:55:00] Bot started
                            </div>
                            <div className="p-2 rounded bg-secondary/30 text-gray-300">
                                [2024-11-24 13:55:05] Monitoring BTC/USDT
                            </div>
                            <div className="p-2 rounded bg-green-500/10 text-green-400">
                                [2024-11-24 13:56:12] Signal detected: BUY
                            </div>
                        </div>
                    </CardContent>
                </Card>
            )}
        </div>
    );
}
