import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { TrendingUp, TrendingDown, Activity, DollarSign } from 'lucide-react';

interface PerformanceStats {
    total_pnl: number;
    total_trades: number;
    win_rate: number;
    sharpe_ratio: number;
    max_drawdown: number;
    profit_factor: number;
}

interface EquityPoint {
    date: string;
    equity: number;
    pnl: number;
}

interface PerformanceDashboardProps {
    botId: string;
}

export const PerformanceDashboard: React.FC<PerformanceDashboardProps> = ({ botId }) => {
    const [stats, setStats] = useState<PerformanceStats | null>(null);
    const [equityData, setEquityData] = useState<EquityPoint[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                // Fetch stats
                const statsRes = await fetch(`http://localhost:8000/api/v1/performance/${botId}/stats`);
                const statsData = await statsRes.json();
                setStats(statsData);

                // Fetch equity curve
                const equityRes = await fetch(`http://localhost:8000/api/v1/performance/${botId}/equity`);
                const equityData = await equityRes.json();
                setEquityData(equityData);
            } catch (error) {
                console.error('Error fetching performance data:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
        const interval = setInterval(fetchData, 10000); // Refresh every 10s
        return () => clearInterval(interval);
    }, [botId]);

    if (loading) {
        return <div className="p-4 text-center text-gray-400">Loading performance data...</div>;
    }

    if (!stats) {
        return <div className="p-4 text-center text-gray-400">No performance data available</div>;
    }

    return (
        <div className="space-y-6">
            {/* Key Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <Card className="bg-[#1E222D] border-[#2A2E39]">
                    <CardContent className="pt-6">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-sm font-medium text-gray-400">Total P&L</p>
                                <h3 className={`text-2xl font-bold ${stats.total_pnl >= 0 ? 'text-[#00C087]' : 'text-[#EF4444]'}`}>
                                    ${stats.total_pnl.toFixed(2)}
                                </h3>
                            </div>
                            <div className={`p-3 rounded-full ${stats.total_pnl >= 0 ? 'bg-[#00C087]/10' : 'bg-[#EF4444]/10'}`}>
                                <DollarSign className={`w-6 h-6 ${stats.total_pnl >= 0 ? 'text-[#00C087]' : 'text-[#EF4444]'}`} />
                            </div>
                        </div>
                    </CardContent>
                </Card>

                <Card className="bg-[#1E222D] border-[#2A2E39]">
                    <CardContent className="pt-6">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-sm font-medium text-gray-400">Win Rate</p>
                                <h3 className="text-2xl font-bold text-white">
                                    {stats.win_rate.toFixed(1)}%
                                </h3>
                            </div>
                            <div className="p-3 rounded-full bg-blue-500/10">
                                <Activity className="w-6 h-6 text-blue-500" />
                            </div>
                        </div>
                        <p className="text-xs text-gray-500 mt-1">{stats.total_trades} total trades</p>
                    </CardContent>
                </Card>

                <Card className="bg-[#1E222D] border-[#2A2E39]">
                    <CardContent className="pt-6">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-sm font-medium text-gray-400">Sharpe Ratio</p>
                                <h3 className="text-2xl font-bold text-white">
                                    {stats.sharpe_ratio.toFixed(2)}
                                </h3>
                            </div>
                            <div className="p-3 rounded-full bg-purple-500/10">
                                <TrendingUp className="w-6 h-6 text-purple-500" />
                            </div>
                        </div>
                    </CardContent>
                </Card>

                <Card className="bg-[#1E222D] border-[#2A2E39]">
                    <CardContent className="pt-6">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-sm font-medium text-gray-400">Max Drawdown</p>
                                <h3 className="text-2xl font-bold text-[#EF4444]">
                                    {stats.max_drawdown.toFixed(2)}%
                                </h3>
                            </div>
                            <div className="p-3 rounded-full bg-[#EF4444]/10">
                                <TrendingDown className="w-6 h-6 text-[#EF4444]" />
                            </div>
                        </div>
                    </CardContent>
                </Card>
            </div>

            {/* Equity Curve Chart */}
            <Card className="bg-[#1E222D] border-[#2A2E39]">
                <CardHeader>
                    <CardTitle className="text-white">Equity Curve</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="h-[300px] w-full">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart data={equityData}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#2A2E39" />
                                <XAxis
                                    dataKey="date"
                                    stroke="#6B7280"
                                    tickFormatter={(value) => new Date(value).toLocaleDateString()}
                                />
                                <YAxis stroke="#6B7280" />
                                <Tooltip
                                    contentStyle={{ backgroundColor: '#1E222D', borderColor: '#2A2E39', color: '#fff' }}
                                    labelFormatter={(value) => new Date(value).toLocaleDateString()}
                                />
                                <Line
                                    type="monotone"
                                    dataKey="equity"
                                    stroke="#00C087"
                                    strokeWidth={2}
                                    dot={false}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </CardContent>
            </Card>
        </div>
    );
};
