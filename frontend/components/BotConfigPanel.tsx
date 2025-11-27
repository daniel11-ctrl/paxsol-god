'use client';

import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
    TrendingUp, Activity, Zap, Grid3x3, DollarSign,
    Shield, Clock, Target, AlertTriangle, CheckCircle2,
    Settings2, BarChart3, Percent, Timer
} from 'lucide-react';

interface BotConfigPanelProps {
    signal: any;
    onDeploy: (config: any) => void;
    botRunning: boolean;
}

interface SliderControlProps {
    label: string;
    value: number;
    min: number;
    max: number;
    step: number;
    unit?: string;
    onChange: (value: number) => void;
    description?: string;
}

interface ToggleControlProps {
    label: string;
    checked: boolean;
    onChange: (value: boolean) => void;
    description?: string;
}

interface SelectControlProps<T extends string | number> {
    label: string;
    value: T;
    options: { value: T; label: string; description?: string }[];
    onChange: (value: T) => void;
    description?: string;
}

export default function BotConfigPanel({ signal, onDeploy, botRunning }: BotConfigPanelProps) {
    const [config, setConfig] = useState({
        // Strategy Selection
        strategy: 'pairs_trading',

        // Trading Mode
        trading_enabled: false,
        sandbox_mode: true,

        // Strategy-Specific Parameters
        // Pairs Trading
        z_score_entry: 2.0,
        z_score_exit: 0.5,
        use_adaptive_threshold: true,

        // Momentum
        rsi_period: 14,
        rsi_overbought: 70,
        rsi_oversold: 30,
        macd_fast: 12,
        macd_slow: 26,
        macd_signal: 9,

        // Mean Reversion
        bb_period: 20,
        bb_std: 2.0,

        // Grid Trading
        grid_levels: 10,
        grid_spacing_pct: 0.5,
        grid_upper_price: 0,
        grid_lower_price: 0,

        // DCA (Dollar Cost Averaging)
        dca_interval_hours: 24,
        dca_amount: 100,
        dca_price_drop_pct: 5,

        // Risk Management
        max_positions: 3,
        max_capital_per_trade: 1000,
        max_total_capital: 3000,
        position_sizing_method: 'fixed', // 'fixed', 'kelly', 'volatility'
        kelly_fraction: 0.25,
        max_drawdown_pct: 10,
        stop_loss_pct: 2,
        take_profit_pct: 5,
        trailing_stop_pct: 1,

        // Execution Settings
        order_type: 'limit', // 'market', 'limit', 'stop_limit'
        slippage_tolerance_pct: 0.1,
        order_timeout_seconds: 30,
        retry_failed_orders: true,
        max_retries: 3,

        // Performance & Monitoring
        min_confidence: 40,
        min_win_rate: 60,
        track_sharpe_ratio: true,
        enable_notifications: true,

        // Schedule & Automation
        trading_hours_start: '00:00',
        trading_hours_end: '23:59',
        trading_days: ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'],
        auto_restart_on_error: true,
        circuit_breaker_losses: 3,
        check_interval_seconds: 5
    });

    const [activeSection, setActiveSection] = useState<'strategy' | 'risk' | 'execution' | 'schedule'>('strategy');

    const strategies = [
        {
            id: 'pairs_trading',
            name: 'Pairs Trading',
            description: 'Statistical arbitrage using cointegration',
            winRate: '80-90%',
            risk: 'Low',
            icon: TrendingUp,
            color: 'text-green-500',
            recommended: true
        },
        {
            id: 'momentum',
            name: 'Momentum',
            description: 'Follow strong trends with RSI/MACD',
            winRate: '60-70%',
            risk: 'Medium',
            icon: Activity,
            color: 'text-blue-500',
            recommended: false
        },
        {
            id: 'mean_reversion',
            name: 'Mean Reversion',
            description: 'Trade oversold/overbought with Bollinger Bands',
            winRate: '70-80%',
            risk: 'Medium',
            icon: Zap,
            color: 'text-yellow-500',
            recommended: false
        },
        {
            id: 'grid_trading',
            name: 'Grid Trading',
            description: 'Place buy/sell orders at regular intervals',
            winRate: '65-75%',
            risk: 'Medium-High',
            icon: Grid3x3,
            color: 'text-purple-500',
            recommended: false
        },
        {
            id: 'dca',
            name: 'Dollar Cost Averaging',
            description: 'Buy at regular intervals regardless of price',
            winRate: '70-85%',
            risk: 'Low',
            icon: DollarSign,
            color: 'text-cyan-500',
            recommended: false
        }
    ];

    const positionSizingMethods = [
        { id: 'fixed', name: 'Fixed Amount', description: 'Same amount per trade' },
        { id: 'kelly', name: 'Kelly Criterion', description: 'Optimal bet sizing based on edge' },
        { id: 'volatility', name: 'Volatility-Based', description: 'Adjust size based on market volatility' }
    ];

    const orderTypes = [
        { id: 'market', name: 'Market Order', description: 'Execute immediately at current price' },
        { id: 'limit', name: 'Limit Order', description: 'Execute at specified price or better' },
        { id: 'stop_limit', name: 'Stop-Limit Order', description: 'Limit order triggered at stop price' }
    ];

    return (
        <div className="space-y-6">
            {/* Section Navigation */}
            <div className="flex gap-2 overflow-x-auto pb-2">
                {[
                    { id: 'strategy', label: 'Strategy', icon: Target },
                    { id: 'risk', label: 'Risk Management', icon: Shield },
                    { id: 'execution', label: 'Execution', icon: Zap },
                    { id: 'schedule', label: 'Schedule', icon: Clock }
                ].map((section) => {
                    const Icon = section.icon;
                    return (
                        <button
                            key={section.id}
                            onClick={() => setActiveSection(section.id as any)}
                            className={`flex items-center gap-2 px-4 py-2 rounded-lg border transition-all whitespace-nowrap ${activeSection === section.id
                                ? 'bg-primary/20 border-primary text-primary'
                                : 'bg-white/5 border-white/10 text-muted-foreground hover:bg-white/10'
                                }`}
                        >
                            <Icon className="h-4 w-4" />
                            {section.label}
                        </button>
                    );
                })}
            </div>

            {/* Strategy Section */}
            {activeSection === 'strategy' && (
                <div className="space-y-6">
                    {/* Trading Mode */}
                    <div>
                        <h4 className="text-sm font-semibold mb-3 flex items-center gap-2">
                            <Settings2 className="h-4 w-4 text-primary" />
                            Trading Mode
                        </h4>
                        <div className="grid grid-cols-2 gap-3">
                            <Card
                                className={`p-4 cursor-pointer transition-all ${config.trading_enabled ? 'bg-green-500/10 border-green-500/30 ring-1 ring-green-500/20' : 'bg-white/5 hover:bg-white/10'
                                    }`}
                                onClick={() => setConfig({ ...config, trading_enabled: !config.trading_enabled })}
                            >
                                <div className="flex items-center gap-3">
                                    <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.trading_enabled ? 'border-green-500 bg-green-500' : 'border-white/30'
                                        }`}>
                                        {config.trading_enabled && <CheckCircle2 className="h-3 w-3 text-white" />}
                                    </div>
                                    <div>
                                        <p className="text-sm font-medium">Live Trading</p>
                                        <p className="text-xs text-muted-foreground">Execute real orders</p>
                                    </div>
                                </div>
                            </Card>

                            <Card
                                className={`p-4 cursor-pointer transition-all ${config.sandbox_mode ? 'bg-purple-500/10 border-purple-500/30 ring-1 ring-purple-500/20' : 'bg-white/5 hover:bg-white/10'
                                    }`}
                                onClick={() => setConfig({ ...config, sandbox_mode: !config.sandbox_mode })}
                            >
                                <div className="flex items-center gap-3">
                                    <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.sandbox_mode ? 'border-purple-500 bg-purple-500' : 'border-white/30'
                                        }`}>
                                        {config.sandbox_mode && <CheckCircle2 className="h-3 w-3 text-white" />}
                                    </div>
                                    <div>
                                        <p className="text-sm font-medium">Sandbox Mode</p>
                                        <p className="text-xs text-muted-foreground">Simulate trades only</p>
                                    </div>
                                </div>
                            </Card>
                        </div>
                    </div>

                    {/* Strategy Selection */}
                    <div>
                        <h4 className="text-sm font-semibold mb-3">Select Strategy</h4>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            {strategies.map((strategy) => {
                                const Icon = strategy.icon;
                                return (
                                    <Card
                                        key={strategy.id}
                                        className={`p-4 cursor-pointer transition-all hover:scale-[1.02] ${config.strategy === strategy.id
                                            ? 'ring-2 ring-primary bg-primary/10 border-primary/30'
                                            : 'hover:bg-white/5'
                                            }`}
                                        onClick={() => setConfig({ ...config, strategy: strategy.id })}
                                    >
                                        <div className="flex items-start justify-between mb-2">
                                            <Icon className={`h-5 w-5 ${strategy.color}`} />
                                            <div className="flex gap-2">
                                                <Badge variant={strategy.risk === 'Low' ? 'buy' : 'neutral'} className="text-xs">
                                                    {strategy.risk}
                                                </Badge>
                                                {strategy.recommended && (
                                                    <Badge variant="default" className="text-xs">Recommended</Badge>
                                                )}
                                            </div>
                                        </div>
                                        <h5 className="font-semibold text-sm mb-1">{strategy.name}</h5>
                                        <p className="text-xs text-muted-foreground mb-2">{strategy.description}</p>
                                        <div className="flex items-center gap-2 text-xs">
                                            <BarChart3 className="h-3 w-3 text-green-500" />
                                            <span className="text-green-500 font-medium">{strategy.winRate}</span>
                                        </div>
                                    </Card>
                                );
                            })}
                        </div>
                    </div>

                    {/* Strategy-Specific Parameters */}
                    <Card className="p-4 bg-gradient-to-br from-primary/5 to-background">
                        <h4 className="text-sm font-semibold mb-4">Strategy Parameters</h4>

                        {config.strategy === 'pairs_trading' && (
                            <div className="space-y-4">
                                <SliderControl
                                    label="Entry Threshold"
                                    value={config.z_score_entry}
                                    min={1.0}
                                    max={3.0}
                                    step={0.1}
                                    unit="σ"
                                    onChange={(v) => setConfig({ ...config, z_score_entry: v })}
                                    description="Higher = fewer but stronger signals"
                                />
                                <SliderControl
                                    label="Exit Threshold"
                                    value={config.z_score_exit}
                                    min={0.0}
                                    max={1.0}
                                    step={0.1}
                                    unit="σ"
                                    onChange={(v) => setConfig({ ...config, z_score_exit: v })}
                                    description="Exit when spread reverts to mean"
                                />
                                <ToggleControl
                                    label="Adaptive Thresholds"
                                    checked={config.use_adaptive_threshold}
                                    onChange={(v) => setConfig({ ...config, use_adaptive_threshold: v })}
                                    description="Automatically adjust based on volatility"
                                />
                            </div>
                        )}

                        {config.strategy === 'momentum' && (
                            <div className="space-y-4">
                                <SliderControl
                                    label="RSI Period"
                                    value={config.rsi_period}
                                    min={7}
                                    max={30}
                                    step={1}
                                    onChange={(v) => setConfig({ ...config, rsi_period: v })}
                                />
                                <SliderControl
                                    label="RSI Overbought"
                                    value={config.rsi_overbought}
                                    min={60}
                                    max={80}
                                    step={5}
                                    onChange={(v) => setConfig({ ...config, rsi_overbought: v })}
                                />
                                <SliderControl
                                    label="RSI Oversold"
                                    value={config.rsi_oversold}
                                    min={20}
                                    max={40}
                                    step={5}
                                    onChange={(v) => setConfig({ ...config, rsi_oversold: v })}
                                />
                            </div>
                        )}

                        {config.strategy === 'mean_reversion' && (
                            <div className="space-y-4">
                                <SliderControl
                                    label="Bollinger Period"
                                    value={config.bb_period}
                                    min={10}
                                    max={50}
                                    step={5}
                                    onChange={(v) => setConfig({ ...config, bb_period: v })}
                                />
                                <SliderControl
                                    label="Standard Deviations"
                                    value={config.bb_std}
                                    min={1.0}
                                    max={3.0}
                                    step={0.5}
                                    unit="σ"
                                    onChange={(v) => setConfig({ ...config, bb_std: v })}
                                />
                            </div>
                        )}

                        {config.strategy === 'grid_trading' && (
                            <div className="space-y-4">
                                <SliderControl
                                    label="Grid Levels"
                                    value={config.grid_levels}
                                    min={5}
                                    max={20}
                                    step={1}
                                    onChange={(v) => setConfig({ ...config, grid_levels: v })}
                                    description="Number of buy/sell orders"
                                />
                                <SliderControl
                                    label="Grid Spacing"
                                    value={config.grid_spacing_pct}
                                    min={0.1}
                                    max={2.0}
                                    step={0.1}
                                    unit="%"
                                    onChange={(v) => setConfig({ ...config, grid_spacing_pct: v })}
                                    description="Distance between grid levels"
                                />
                            </div>
                        )}

                        {config.strategy === 'dca' && (
                            <div className="space-y-4">
                                <SliderControl
                                    label="Interval"
                                    value={config.dca_interval_hours}
                                    min={1}
                                    max={168}
                                    step={1}
                                    unit="hours"
                                    onChange={(v) => setConfig({ ...config, dca_interval_hours: v })}
                                />
                                <SliderControl
                                    label="Amount per Buy"
                                    value={config.dca_amount}
                                    min={10}
                                    max={1000}
                                    step={10}
                                    unit="$"
                                    onChange={(v) => setConfig({ ...config, dca_amount: v })}
                                />
                                <SliderControl
                                    label="Price Drop Trigger"
                                    value={config.dca_price_drop_pct}
                                    min={1}
                                    max={20}
                                    step={1}
                                    unit="%"
                                    onChange={(v) => setConfig({ ...config, dca_price_drop_pct: v })}
                                    description="Buy when price drops by this amount"
                                />
                            </div>
                        )}
                    </Card>
                </div>
            )}

            {/* Risk Management Section */}
            {activeSection === 'risk' && (
                <div className="space-y-6">
                    {/* Position Sizing */}
                    <div>
                        <h4 className="text-sm font-semibold mb-3 flex items-center gap-2">
                            <Target className="h-4 w-4 text-primary" />
                            Position Sizing
                        </h4>
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-4">
                            {positionSizingMethods.map((method) => (
                                <Card
                                    key={method.id}
                                    className={`p-3 cursor-pointer transition-all ${config.position_sizing_method === method.id
                                        ? 'ring-2 ring-primary bg-primary/10'
                                        : 'hover:bg-white/5'
                                        }`}
                                    onClick={() => setConfig({ ...config, position_sizing_method: method.id })}
                                >
                                    <p className="text-sm font-medium mb-1">{method.name}</p>
                                    <p className="text-xs text-muted-foreground">{method.description}</p>
                                </Card>
                            ))}
                        </div>

                        {config.position_sizing_method === 'kelly' && (
                            <SliderControl
                                label="Kelly Fraction"
                                value={config.kelly_fraction}
                                min={0.1}
                                max={1.0}
                                step={0.05}
                                onChange={(v) => setConfig({ ...config, kelly_fraction: v })}
                                description="Fraction of Kelly bet size (0.25 = quarter Kelly)"
                            />
                        )}
                    </div>

                    {/* Capital Limits */}
                    <Card className="p-4 bg-gradient-to-br from-yellow-500/5 to-background border-yellow-500/20">
                        <h4 className="text-sm font-semibold mb-4 flex items-center gap-2">
                            <DollarSign className="h-4 w-4 text-yellow-500" />
                            Capital Limits
                        </h4>
                        <div className="space-y-4">
                            <SliderControl
                                label="Max Positions"
                                value={config.max_positions}
                                min={1}
                                max={10}
                                step={1}
                                onChange={(v) => setConfig({ ...config, max_positions: v })}
                            />
                            <SliderControl
                                label="Capital per Trade"
                                value={config.max_capital_per_trade}
                                min={100}
                                max={10000}
                                step={100}
                                unit="$"
                                onChange={(v) => setConfig({ ...config, max_capital_per_trade: v })}
                            />
                            <SliderControl
                                label="Total Capital"
                                value={config.max_total_capital}
                                min={500}
                                max={50000}
                                step={500}
                                unit="$"
                                onChange={(v) => setConfig({ ...config, max_total_capital: v })}
                            />
                        </div>
                    </Card>

                    {/* Stop Loss & Take Profit */}
                    <Card className="p-4 bg-gradient-to-br from-red-500/5 to-background border-red-500/20">
                        <h4 className="text-sm font-semibold mb-4 flex items-center gap-2">
                            <Shield className="h-4 w-4 text-red-500" />
                            Stop Loss & Take Profit
                        </h4>
                        <div className="space-y-4">
                            <SliderControl
                                label="Stop Loss"
                                value={config.stop_loss_pct}
                                min={0.5}
                                max={10}
                                step={0.5}
                                unit="%"
                                onChange={(v) => setConfig({ ...config, stop_loss_pct: v })}
                            />
                            <SliderControl
                                label="Take Profit"
                                value={config.take_profit_pct}
                                min={1}
                                max={20}
                                step={1}
                                unit="%"
                                onChange={(v) => setConfig({ ...config, take_profit_pct: v })}
                            />
                            <SliderControl
                                label="Trailing Stop"
                                value={config.trailing_stop_pct}
                                min={0.1}
                                max={5}
                                step={0.1}
                                unit="%"
                                onChange={(v) => setConfig({ ...config, trailing_stop_pct: v })}
                            />
                        </div>
                    </Card>

                    {/* Drawdown Protection */}
                    <Card className="p-4 bg-gradient-to-br from-orange-500/5 to-background border-orange-500/20">
                        <h4 className="text-sm font-semibold mb-4 flex items-center gap-2">
                            <AlertTriangle className="h-4 w-4 text-orange-500" />
                            Drawdown Protection
                        </h4>
                        <div className="space-y-4">
                            <SliderControl
                                label="Max Drawdown"
                                value={config.max_drawdown_pct}
                                min={5}
                                max={30}
                                step={5}
                                unit="%"
                                onChange={(v) => setConfig({ ...config, max_drawdown_pct: v })}
                                description="Stop trading if drawdown exceeds this"
                            />
                            <SliderControl
                                label="Circuit Breaker"
                                value={config.circuit_breaker_losses}
                                min={1}
                                max={10}
                                step={1}
                                unit="losses"
                                onChange={(v) => setConfig({ ...config, circuit_breaker_losses: v })}
                                description="Stop after consecutive losses"
                            />
                        </div>
                    </Card>
                </div>
            )}

            {/* Execution Section */}
            {activeSection === 'execution' && (
                <div className="space-y-6">
                    {/* Order Type */}
                    <div>
                        <h4 className="text-sm font-semibold mb-3">Order Type</h4>
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                            {orderTypes.map((type) => (
                                <Card
                                    key={type.id}
                                    className={`p-3 cursor-pointer transition-all ${config.order_type === type.id
                                        ? 'ring-2 ring-primary bg-primary/10'
                                        : 'hover:bg-white/5'
                                        }`}
                                    onClick={() => setConfig({ ...config, order_type: type.id })}
                                >
                                    <p className="text-sm font-medium mb-1">{type.name}</p>
                                    <p className="text-xs text-muted-foreground">{type.description}</p>
                                </Card>
                            ))}
                        </div>
                    </div>

                    {/* Execution Parameters */}
                    <Card className="p-4">
                        <h4 className="text-sm font-semibold mb-4">Execution Parameters</h4>
                        <div className="space-y-4">
                            <SliderControl
                                label="Slippage Tolerance"
                                value={config.slippage_tolerance_pct}
                                min={0.05}
                                max={1.0}
                                step={0.05}
                                unit="%"
                                onChange={(v) => setConfig({ ...config, slippage_tolerance_pct: v })}
                            />
                            <SliderControl
                                label="Order Timeout"
                                value={config.order_timeout_seconds}
                                min={10}
                                max={120}
                                step={10}
                                unit="sec"
                                onChange={(v) => setConfig({ ...config, order_timeout_seconds: v })}
                            />
                            <ToggleControl
                                label="Retry Failed Orders"
                                checked={config.retry_failed_orders}
                                onChange={(v) => setConfig({ ...config, retry_failed_orders: v })}
                            />
                            {config.retry_failed_orders && (
                                <SliderControl
                                    label="Max Retries"
                                    value={config.max_retries}
                                    min={1}
                                    max={5}
                                    step={1}
                                    onChange={(v) => setConfig({ ...config, max_retries: v })}
                                />
                            )}
                        </div>
                    </Card>

                    {/* Performance Filters */}
                    <Card className="p-4">
                        <h4 className="text-sm font-semibold mb-4">Performance Filters</h4>
                        <div className="space-y-4">
                            <SliderControl
                                label="Min Confidence"
                                value={config.min_confidence}
                                min={20}
                                max={80}
                                step={5}
                                unit="%"
                                onChange={(v) => setConfig({ ...config, min_confidence: v })}
                                description="Only trade signals above this confidence"
                            />
                            <SliderControl
                                label="Min Win Rate"
                                value={config.min_win_rate}
                                min={50}
                                max={90}
                                step={5}
                                unit="%"
                                onChange={(v) => setConfig({ ...config, min_win_rate: v })}
                                description="Pause if win rate drops below this"
                            />
                            <ToggleControl
                                label="Track Sharpe Ratio"
                                checked={config.track_sharpe_ratio}
                                onChange={(v) => setConfig({ ...config, track_sharpe_ratio: v })}
                                description="Monitor risk-adjusted returns"
                            />
                        </div>
                    </Card>
                </div>
            )}

            {/* Schedule Section */}
            {activeSection === 'schedule' && (
                <div className="space-y-6">
                    {/* Trading Hours */}
                    <Card className="p-4">
                        <h4 className="text-sm font-semibold mb-4 flex items-center gap-2">
                            <Clock className="h-4 w-4 text-primary" />
                            Trading Hours
                        </h4>
                        <div className="grid grid-cols-2 gap-4 mb-4">
                            <div>
                                <label className="block text-sm mb-2">Start Time</label>
                                <input
                                    type="time"
                                    value={config.trading_hours_start}
                                    onChange={(e) => setConfig({ ...config, trading_hours_start: e.target.value })}
                                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 focus:border-primary focus:outline-none"
                                />
                            </div>
                            <div>
                                <label className="block text-sm mb-2">End Time</label>
                                <input
                                    type="time"
                                    value={config.trading_hours_end}
                                    onChange={(e) => setConfig({ ...config, trading_hours_end: e.target.value })}
                                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 focus:border-primary focus:outline-none"
                                />
                            </div>
                        </div>

                        {/* Trading Days */}
                        <div>
                            <label className="block text-sm mb-2">Trading Days</label>
                            <div className="flex gap-2 flex-wrap">
                                {['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'].map((day) => (
                                    <button
                                        key={day}
                                        onClick={() => {
                                            const days = config.trading_days.includes(day)
                                                ? config.trading_days.filter(d => d !== day)
                                                : [...config.trading_days, day];
                                            setConfig({ ...config, trading_days: days });
                                        }}
                                        className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${config.trading_days.includes(day)
                                            ? 'bg-primary text-white'
                                            : 'bg-white/5 text-muted-foreground hover:bg-white/10'
                                            }`}
                                    >
                                        {day.toUpperCase()}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </Card>

                    {/* Automation */}
                    <Card className="p-4">
                        <h4 className="text-sm font-semibold mb-4">Automation</h4>
                        <div className="space-y-4">
                            <ToggleControl
                                label="Auto-Restart on Error"
                                checked={config.auto_restart_on_error}
                                onChange={(v) => setConfig({ ...config, auto_restart_on_error: v })}
                                description="Automatically restart bot if it crashes"
                            />
                            <ToggleControl
                                label="Enable Notifications"
                                checked={config.enable_notifications}
                                onChange={(v) => setConfig({ ...config, enable_notifications: v })}
                                description="Get alerts for trades and errors"
                            />
                            <SliderControl
                                label="Check Interval"
                                value={config.check_interval_seconds}
                                min={1}
                                max={60}
                                step={1}
                                unit="sec"
                                onChange={(v) => setConfig({ ...config, check_interval_seconds: v })}
                                description="How often to check for signals"
                            />
                        </div>
                    </Card>
                </div>
            )}

            {/* Deploy Button */}
            <div className="pt-6 border-t border-white/10">
                <Button
                    onClick={() => onDeploy(config)}
                    disabled={botRunning}
                    className="w-full shadow-lg shadow-primary/25 h-12 text-base"
                >
                    {botRunning ? (
                        <>
                            <CheckCircle2 className="mr-2 h-5 w-5" />
                            Bot Running
                        </>
                    ) : (
                        <>
                            <Zap className="mr-2 h-5 w-5" />
                            Deploy Trading Bot
                        </>
                    )}
                </Button>

                {!config.trading_enabled && (
                    <p className="text-xs text-center text-muted-foreground mt-3">
                        Paper trading mode - no real orders will be executed
                    </p>
                )}
            </div>
        </div>
    );
}

// Helper Components
function SliderControl({ label, value, min, max, step, unit = '', onChange, description }: SliderControlProps) {
    return (
        <div>
            <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-medium">{label}</label>
                <span className="text-sm text-primary font-semibold">
                    {value.toFixed(step < 1 ? 1 : 0)}{unit}
                </span>
            </div>
            <input
                type="range"
                min={min}
                max={max}
                step={step}
                value={value}
                onChange={(e) => onChange(parseFloat(e.target.value))}
                className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
            />
            {description && (
                <p className="text-xs text-muted-foreground mt-1">{description}</p>
            )}
        </div>
    );
}

function ToggleControl({ label, checked, onChange, description }: ToggleControlProps) {
    return (
        <div className="flex items-start justify-between">
            <div className="flex-1">
                <p className="text-sm font-medium">{label}</p>
                {description && (
                    <p className="text-xs text-muted-foreground mt-0.5">{description}</p>
                )}
            </div>
            <button
                onClick={() => onChange(!checked)}
                className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${checked ? 'bg-primary' : 'bg-white/20'
                    }`}
            >
                <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${checked ? 'translate-x-6' : 'translate-x-1'
                        }`}
                />
            </button>
        </div>
    );
}
