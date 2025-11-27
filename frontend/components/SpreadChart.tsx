'use client';

import { Card } from '@/components/ui/card';
import { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';

interface SpreadChartProps {
    symbolA: string;
    symbolB: string;
    zScore: number;
}

export default function SpreadChart({ symbolA, symbolB, zScore }: SpreadChartProps) {
    const [data, setData] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                // Fetch historical data for both symbols
                const [resA, resB] = await Promise.all([
                    fetch(`http://localhost:8000/api/v1/signals/klines?symbol=${symbolA}&interval=1h&limit=100`),
                    fetch(`http://localhost:8000/api/v1/signals/klines?symbol=${symbolB}&interval=1h&limit=100`)
                ]);

                const [dataA, dataB] = await Promise.all([resA.json(), resB.json()]);

                if (dataA.candles && dataB.candles) {
                    // Calculate spread for each timestamp
                    const spreadData = dataA.candles.map((candleA: any, idx: number) => {
                        const candleB = dataB.candles[idx];
                        if (!candleB) return null;

                        // Simple spread calculation: log(A) - beta * log(B)
                        // For visualization, we'll use a simplified version
                        const spread = Math.log(candleA.close) - Math.log(candleB.close);

                        return {
                            time: new Date(candleA.time * 1000).toLocaleTimeString(),
                            spread: spread,
                            priceA: candleA.close,
                            priceB: candleB.close
                        };
                    }).filter(Boolean);

                    setData(spreadData);
                }
            } catch (error) {
                console.error('Error fetching chart data:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, [symbolA, symbolB]);

    if (loading) {
        return (
            <Card className="p-6">
                <p className="text-center text-muted-foreground">Loading chart...</p>
            </Card>
        );
    }

    return (
        <Card className="p-6">
            <h3 className="text-lg font-semibold mb-4">Spread Chart</h3>
            <div className="mb-4 flex items-center gap-4">
                <div className="flex items-center gap-2">
                    <div className="w-3 h-3 bg-blue-500 rounded-full"></div>
                    <span className="text-sm">Spread (Log Scale)</span>
                </div>
                <div className="flex items-center gap-2">
                    <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                    <span className="text-sm">Mean</span>
                </div>
                <div className="px-3 py-1 bg-primary/10 rounded-lg">
                    <span className="text-sm font-medium">Current Z-Score: {zScore.toFixed(2)}</span>
                </div>
            </div>
            <ResponsiveContainer width="100%" height={300}>
                <LineChart data={data}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                    <XAxis
                        dataKey="time"
                        stroke="#888"
                        tick={{ fontSize: 12 }}
                    />
                    <YAxis
                        stroke="#888"
                        tick={{ fontSize: 12 }}
                    />
                    <Tooltip
                        contentStyle={{
                            backgroundColor: '#1a1a1a',
                            border: '1px solid #333',
                            borderRadius: '8px'
                        }}
                    />
                    <Legend />
                    <ReferenceLine y={0} stroke="#22c55e" strokeDasharray="3 3" label="Mean" />
                    <ReferenceLine y={2} stroke="#ef4444" strokeDasharray="3 3" label="+2σ" />
                    <ReferenceLine y={-2} stroke="#ef4444" strokeDasharray="3 3" label="-2σ" />
                    <Line
                        type="monotone"
                        dataKey="spread"
                        stroke="#3b82f6"
                        strokeWidth={2}
                        dot={false}
                    />
                </LineChart>
            </ResponsiveContainer>
        </Card>
    );
}
