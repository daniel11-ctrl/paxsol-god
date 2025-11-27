import React, { useEffect, useState } from 'react';
import { getActiveBots, stopBot } from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Activity, TrendingUp, TrendingDown, Power, BarChart2 } from 'lucide-react';
import PerformanceModal from './PerformanceModal';
import { useToast } from '../store/toast';

export default function ActiveBotsList() {
    const [bots, setBots] = useState<Record<string, any>>({});
    const [loading, setLoading] = useState(true);
    const [selectedBotId, setSelectedBotId] = useState<string | null>(null);
    const toast = useToast();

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

    useEffect(() => {
        fetchBots();
        const interval = setInterval(fetchBots, 5000); // Refresh every 5s
        return () => clearInterval(interval);
    }, []);

    const handleStopBot = async (botId: string) => {
        try {
            // Note: The API currently only supports stopping a specific bot if we update the endpoint
            // For now, we use the global stopBot if it's the only one, or we need to update the API
            // The current stopBot() stops the single global bot instance.
            // If we have multiple bots, we need a specific stop endpoint.
            // Assuming for now we just call the global stop for the demo or if ID matches.
            await stopBot();
            toast.push("Bot stopped", "success");
            fetchBots();
        } catch (error) {
            toast.push("Failed to stop bot", "error");
        }
    };

    if (loading) return <div className="animate-pulse h-20 bg-white/5 rounded-xl mb-8" />;

    if (Object.keys(bots).length === 0) return null;

    return (
        <div className="mb-8">
            <div className="flex items-center gap-2 mb-4">
                <Activity className="w-5 h-5 text-green-400" />
                <h2 className="text-xl font-bold text-white">Active Bots</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Object.entries(bots).map(([botId, stats]) => (
                    <Card key={botId} className="bg-[#1E222D] border-[#2A2E39] hover:border-primary/30 transition-all">
                        <CardHeader className="pb-2">
                            <div className="flex justify-between items-start">
                                <div>
                                    <CardTitle className="text-base font-medium text-white mb-1">
                                        {botId.split('_').slice(1).join(' ')}
                                    </CardTitle>
                                    <Badge variant="outline" className="bg-green-500/10 text-green-400 border-green-500/20">
                                        Running
                                    </Badge>
                                </div>
                                <div className="flex gap-2">
                                    <Button
                                        variant="ghost"
                                        size="icon"
                                        className="h-8 w-8 text-muted-foreground hover:text-white"
                                        onClick={() => setSelectedBotId(botId)}
                                    >
                                        <BarChart2 className="w-4 h-4" />
                                    </Button>
                                    <Button
                                        variant="ghost"
                                        size="icon"
                                        className="h-8 w-8 text-red-400 hover:text-red-300 hover:bg-red-500/10"
                                        onClick={() => handleStopBot(botId)}
                                    >
                                        <Power className="w-4 h-4" />
                                    </Button>
                                </div>
                            </div>
                        </CardHeader>
                        <CardContent>
                            <div className="grid grid-cols-2 gap-4 mb-4">
                                <div>
                                    <p className="text-xs text-gray-500 mb-1">Total P&L</p>
                                    <p className={`font-mono font-bold ${stats.total_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                        ${stats.total_pnl?.toFixed(2) || "0.00"}
                                    </p>
                                </div>
                                <div>
                                    <p className="text-xs text-gray-500 mb-1">Win Rate</p>
                                    <p className="font-mono font-bold text-white">
                                        {stats.win_rate ? (stats.win_rate * 100).toFixed(1) : "0.0"}%
                                    </p>
                                </div>
                            </div>

                            <Button
                                className="w-full bg-primary/10 hover:bg-primary/20 text-primary border border-primary/20"
                                onClick={() => setSelectedBotId(botId)}
                            >
                                View Performance
                            </Button>
                        </CardContent>
                    </Card>
                ))}
            </div>

            {selectedBotId && (
                <PerformanceModal
                    botId={selectedBotId}
                    onClose={() => setSelectedBotId(null)}
                />
            )}
        </div>
    );
}
