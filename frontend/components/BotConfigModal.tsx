'use client';

import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
    Bot, X, TrendingUp, Shield, Settings, Zap,
    AlertCircle, CheckCircle2, Play, Activity
} from 'lucide-react';
import { createBot } from '@/lib/api';
import { useToast } from '@/store/toast';

interface BotConfigModalProps {
    signal: any;
    onClose: () => void;
    onDeploy: (config: any) => void;
}

export default function BotConfigModal({ signal, onClose, onDeploy }: BotConfigModalProps) {
    const [step, setStep] = useState(1);
    const [deploying, setDeploying] = useState(false);
    const toast = useToast();
    const [config, setConfig] = useState({
        // Strategy
        strategy: 'pairs_trading',

        // Trading Preferences
        trading_enabled: false,
        sandbox_mode: true,

        // Strategy Parameters (Legacy - for pairs trading)
        z_score_entry: 2.0,
        z_score_exit: 0.5,
        use_adaptive_threshold: true,

        // Position Sizing (NEW)
        position_sizing_method: 'kelly' as 'kelly' | 'atr' | 'fixed' | 'risk_parity',
        risk_per_trade_pct: 0.025, // 2.5%
        kelly_fraction: 0.25, // 25% Kelly

        // Entry Filters (NEW)
        require_volume_confirmation: true,
        min_volume_multiplier: 2.0,
        require_trend_alignment: true,
        trend_timeframe: '4h',
        use_rsi_filter: false,
        min_rsi: 30,
        max_rsi: 70,
        use_adx_filter: false,
        min_adx: 25,

        // Take Profit Strategy (NEW)
        tp_strategy: 'scaled' as 'scaled' | 'single' | 'trailing',

        // Stop Loss Strategy (NEW)
        stop_loss_method: 'atr' as 'atr' | 'fixed' | 'chandelier',
        atr_multiplier: 2.5,
        move_to_breakeven_at_r: 1.0,

        // Risk Management
        max_positions: 3,
        max_capital_per_pair: 1000,
        stop_multiplier: 1,
        trailing_stop_pct: 0.05,
        min_confidence: 40,

        // Time-Based (NEW)
        max_hold_hours: 24,
        trading_hours_start: '09:30',
        trading_hours_end: '16:00',

        // Portfolio Risk (NEW)
        max_portfolio_drawdown_pct: 0.10,
        max_correlation: 0.7,
        max_exposure_per_asset_pct: 0.20,

        // Execution
        check_interval: 5
    });

    const strategies = [
        {
            id: 'pairs_trading',
            name: 'Pairs Trading',
            description: 'Statistical arbitrage using cointegration',
            winRate: '80-90%',
            risk: 'Low',
            icon: TrendingUp,
            color: 'text-green-500'
        },
        {
            id: 'momentum',
            name: 'Momentum',
            description: 'Follow strong trends with RSI/MACD',
            winRate: '60-70%',
            risk: 'Medium',
            icon: Activity,
            color: 'text-blue-500'
        },
        {
            id: 'mean_reversion',
            name: 'Mean Reversion',
            description: 'Trade oversold/overbought levels',
            winRate: '70-80%',
            risk: 'Medium',
            icon: Zap,
            color: 'text-yellow-500'
        }
    ];

    const handleDeploy = async () => {
        setDeploying(true);
        try {
            const { strategy, ...restConfig } = config;
            const botConfig = {
                name: `${signal?.symbol}_${strategy}_bot`,
                strategy,
                pairs: [[signal?.symbol || 'BTCUSDT', 'ETHUSDT']],
                ...restConfig,
                enable_auto_trading: config.trading_enabled
            };

            const result = await createBot(botConfig);

            if (result.status === 'success') {
                toast.push(`Bot deployed successfully! ID: ${result.bot_id}`, 'success');
                onDeploy(config);
                onClose();
            } else {
                toast.push('Bot deployment failed', 'error');
            }
        } catch (error: any) {
            console.error('Error deploying bot:', error);
            toast.push(error.response?.data?.detail || 'Bot deployment failed', 'error');
        } finally {
            setDeploying(false);
        }
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 pt-20">
            <Card className="w-full max-w-4xl max-h-[85vh] overflow-y-auto bg-gradient-to-br from-background to-background/95 border-2 border-primary/20 shadow-2xl">
                {/* Header */}
                <div className="sticky top-0 bg-background/95 backdrop-blur-sm border-b border-white/10 p-6 flex justify-between items-center">
                    <div>
                        <h2 className="text-2xl font-bold flex items-center gap-3">
                            <Bot className="h-7 w-7 text-primary" />
                            Deploy Trading Bot
                        </h2>
                        <p className="text-sm text-muted-foreground mt-1">
                            Configure and deploy automated trading for {signal?.symbol || 'this signal'}
                        </p>
                    </div>
                    <Button variant="ghost" size="icon" onClick={onClose}>
                        <X className="h-5 w-5" />
                    </Button>
                </div>

                {/* Progress Steps */}
                <div className="px-6 py-4 border-b border-white/5">
                    <div className="flex items-center justify-between max-w-md mx-auto">
                        {['Configure', 'Deploy'].map((label, idx) => (
                            <div key={label} className="flex items-center">
                                <div className={`flex items-center gap-2 ${step > idx + 1 ? 'text-green-500' : step === idx + 1 ? 'text-primary' : 'text-muted-foreground'}`}>
                                    <div className={`w-8 h-8 rounded-full flex items-center justify-center border-2 ${step > idx + 1 ? 'border-green-500 bg-green-500/20' :
                                        step === idx + 1 ? 'border-primary bg-primary/20' :
                                            'border-white/20'
                                        }`}>
                                        {step > idx + 1 ? <CheckCircle2 className="h-4 w-4" /> : idx + 1}
                                    </div>
                                    <span className="text-sm font-medium hidden sm:inline">{label}</span>
                                </div>
                                {idx < 1 && <div className={`w-24 h-0.5 mx-2 ${step > idx + 1 ? 'bg-green-500' : 'bg-white/20'}`} />}
                            </div>
                        ))}
                    </div>
                </div>

                {/* Content */}
                <div className="p-6">
                    {/* Step 1: Comprehensive Configuration */}
                    {step === 1 && (
                        <div className="space-y-6">
                            <h3 className="text-lg font-semibold">Bot Configuration</h3>

                            {/* Strategy Selection */}
                            <div>
                                <h4 className="text-md font-semibold mb-4">Choose Strategy</h4>
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                    {strategies.map((strategy) => {
                                        const Icon = strategy.icon;
                                        return (
                                            <Card
                                                key={strategy.id}
                                                className={`p-5 cursor-pointer transition-all hover:scale-105 ${config.strategy === strategy.id
                                                    ? 'ring-2 ring-primary bg-primary/10'
                                                    : 'hover:bg-white/5'
                                                    }`}
                                                onClick={() => setConfig({ ...config, strategy: strategy.id })}
                                            >
                                                <div className="flex items-start justify-between mb-3">
                                                    <Icon className={`h-6 w-6 ${strategy.color}`} />
                                                    <Badge variant={strategy.risk === 'Low' ? 'buy' : 'neutral'} className="text-xs">
                                                        {strategy.risk}
                                                    </Badge>
                                                </div>
                                                <h4 className="font-semibold mb-1">{strategy.name}</h4>
                                                <p className="text-xs text-muted-foreground mb-3">{strategy.description}</p>
                                                <div className="flex items-center gap-2 text-xs">
                                                    <TrendingUp className="h-3 w-3 text-green-500" />
                                                    <span className="text-green-500 font-medium">{strategy.winRate}</span>
                                                </div>
                                            </Card>
                                        );
                                    })}
                                </div>
                            </div>

                            {/* Trading Preferences */}
                            <div className="space-y-4 pt-4 border-t border-white/10">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <Settings className="h-5 w-5 text-primary" />
                                    Trading Preferences
                                </h4>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    <Card className={`p-4 cursor-pointer transition-all ${config.trading_enabled ? 'bg-green-500/10 border-green-500/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, trading_enabled: !config.trading_enabled })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.trading_enabled ? 'border-green-500 bg-green-500' : 'border-white/30'
                                                }`}>
                                                {config.trading_enabled && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium">Trading Enabled</p>
                                                <p className="text-xs text-muted-foreground">Execute trades automatically</p>
                                            </div>
                                        </div>
                                    </Card>

                                    <Card className={`p-4 cursor-pointer transition-all ${config.sandbox_mode ? 'bg-purple-500/10 border-purple-500/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, sandbox_mode: !config.sandbox_mode })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.sandbox_mode ? 'border-purple-500 bg-purple-500' : 'border-white/30'
                                                }`}>
                                                {config.sandbox_mode && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium">Sandbox Mode</p>
                                                <p className="text-xs text-muted-foreground">Simulate trades only</p>
                                            </div>
                                        </div>
                                    </Card>
                                </div>
                            </div>

                            {/* Position Sizing */}
                            <div className="space-y-4 pt-4 border-t border-white/10">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <TrendingUp className="h-4 w-4 text-primary" />
                                    Position Sizing
                                </h4>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                    {[
                                        { id: 'kelly', name: 'Kelly Criterion', desc: 'Optimal sizing', badge: 'Pro' },
                                        { id: 'atr', name: 'ATR-Based', desc: 'Volatility-based', badge: 'Advanced' },
                                        { id: 'fixed', name: 'Fixed Capital', desc: 'Simple fixed', badge: 'Basic' },
                                        { id: 'risk_parity', name: 'Risk Parity', desc: 'Equal risk', badge: 'Pro' }
                                    ].map((method) => (
                                        <Card
                                            key={method.id}
                                            className={`p-3 cursor-pointer transition-all ${config.position_sizing_method === method.id
                                                ? 'ring-2 ring-primary bg-primary/10'
                                                : 'hover:bg-white/5'
                                                }`}
                                            onClick={() => setConfig({ ...config, position_sizing_method: method.id as 'kelly' | 'atr' | 'fixed' | 'risk_parity' })}
                                        >
                                            <div className="flex items-start justify-between">
                                                <div>
                                                    <h5 className="font-semibold text-sm">{method.name}</h5>
                                                    <p className="text-xs text-muted-foreground">{method.desc}</p>
                                                </div>
                                                <Badge variant={method.badge === 'Pro' ? 'buy' : 'neutral'} className="text-xs">
                                                    {method.badge}
                                                </Badge>
                                            </div>
                                        </Card>
                                    ))}
                                </div>

                                {/* Risk per Trade */}
                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Risk per Trade: <span className="text-primary">{(config.risk_per_trade_pct * 100).toFixed(1)}%</span>
                                    </label>
                                    <input
                                        type="range"
                                        min="0.5"
                                        max="5.0"
                                        step="0.1"
                                        value={config.risk_per_trade_pct * 100}
                                        onChange={(e) => setConfig({ ...config, risk_per_trade_pct: parseFloat(e.target.value) / 100 })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                </div>
                            </div>

                            {/* Entry Filters */}
                            <div className="space-y-4 pt-4 border-t border-white/10">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <Activity className="h-4 w-4 text-primary" />
                                    Entry Filters
                                </h4>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                    <Card className={`p-3 cursor-pointer transition-all ${config.require_volume_confirmation ? 'bg-primary/10 border-primary/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, require_volume_confirmation: !config.require_volume_confirmation })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.require_volume_confirmation ? 'border-primary bg-primary' : 'border-white/30'}`}>
                                                {config.require_volume_confirmation && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium text-sm">Volume Confirmation</p>
                                                <p className="text-xs text-muted-foreground">2x avg volume</p>
                                            </div>
                                        </div>
                                    </Card>

                                    <Card className={`p-3 cursor-pointer transition-all ${config.require_trend_alignment ? 'bg-primary/10 border-primary/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, require_trend_alignment: !config.require_trend_alignment })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.require_trend_alignment ? 'border-primary bg-primary' : 'border-white/30'}`}>
                                                {config.require_trend_alignment && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium text-sm">Trend Alignment</p>
                                                <p className="text-xs text-muted-foreground">4h trend filter</p>
                                            </div>
                                        </div>
                                    </Card>
                                </div>
                            </div>

                            {/* Risk Management */}
                            <div className="space-y-4 pt-4 border-t border-white/10">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <Shield className="h-5 w-5 text-yellow-500" />
                                    Risk Management
                                </h4>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                    <div>
                                        <label className="block text-sm font-medium mb-3">
                                            Max Positions: <span className="text-primary">{config.max_positions}</span>
                                        </label>
                                        <input
                                            type="range"
                                            min="1"
                                            max="5"
                                            value={config.max_positions}
                                            onChange={(e) => setConfig({ ...config, max_positions: parseInt(e.target.value) })}
                                            className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                        />
                                    </div>

                                    <div>
                                        <label className="block text-sm font-medium mb-3">
                                            Stop Loss: <span className="text-primary">{config.stop_multiplier}x</span>
                                        </label>
                                        <input
                                            type="range"
                                            min="1"
                                            max="3"
                                            step="0.5"
                                            value={config.stop_multiplier}
                                            onChange={(e) => setConfig({ ...config, stop_multiplier: parseFloat(e.target.value) })}
                                            className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                        />
                                    </div>
                                </div>
                            </div>

                            {/* Take Profit */}
                            <div className="space-y-4 pt-4 border-t border-white/10">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <Zap className="h-4 w-4 text-yellow-500" />
                                    Take Profit
                                </h4>

                                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                                    {[
                                        { id: 'scaled', name: 'Scaled Exits', desc: '25/25/50 @ 1R/2R/3R' },
                                        { id: 'single', name: 'Single Target', desc: '100% at one level' },
                                        { id: 'trailing', name: 'Trailing', desc: 'Let profits run' }
                                    ].map((tp) => (
                                        <Card
                                            key={tp.id}
                                            className={`p-3 cursor-pointer transition-all ${config.tp_strategy === tp.id
                                                ? 'ring-2 ring-primary bg-primary/10'
                                                : 'hover:bg-white/5'
                                                }`}
                                            onClick={() => setConfig({ ...config, tp_strategy: tp.id as 'scaled' | 'single' | 'trailing' })}
                                        >
                                            <h5 className="font-semibold text-sm mb-1">{tp.name}</h5>
                                            <p className="text-xs text-muted-foreground">{tp.desc}</p>
                                        </Card>
                                    ))}
                                </div>
                            </div>
                        </div>
                    )}


                    {/* Step 2: Advanced Strategy Parameters */}
                    {step === 2 && (
                        <div className="space-y-6">
                            <h3 className="text-lg font-semibold">Advanced Strategy Parameters</h3>

                            {/* Position Sizing */}
                            <div className="space-y-4">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <TrendingUp className="h-4 w-4 text-primary" />
                                    Position Sizing Method
                                </h4>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                    {[
                                        { id: 'kelly', name: 'Kelly Criterion', desc: 'Optimal bet sizing (Recommended)', badge: 'Pro' },
                                        { id: 'atr', name: 'ATR-Based', desc: 'Size based on volatility', badge: 'Advanced' },
                                        { id: 'fixed', name: 'Fixed Capital', desc: 'Simple fixed amount', badge: 'Basic' },
                                        { id: 'risk_parity', name: 'Risk Parity', desc: 'Equal risk per position', badge: 'Pro' }
                                    ].map((method) => (
                                        <Card
                                            key={method.id}
                                            className={`p-3 cursor-pointer transition-all hover:scale-105 ${config.position_sizing_method === method.id
                                                ? 'ring-2 ring-primary bg-primary/10'
                                                : 'hover:bg-white/5'
                                                }`}
                                            onClick={() => setConfig({ ...config, position_sizing_method: method.id as 'kelly' | 'atr' | 'fixed' | 'risk_parity' })}
                                        >
                                            <div className="flex items-start justify-between mb-2">
                                                <h5 className="font-semibold text-sm">{method.name}</h5>
                                                <Badge variant={method.badge === 'Pro' ? 'buy' : 'neutral'} className="text-xs">
                                                    {method.badge}
                                                </Badge>
                                            </div>
                                            <p className="text-xs text-muted-foreground">{method.desc}</p>
                                        </Card>
                                    ))}
                                </div>

                                {/* Risk per Trade */}
                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Risk per Trade: <span className="text-primary">{(config.risk_per_trade_pct * 100).toFixed(1)}%</span>
                                        {config.position_sizing_method === 'kelly' && <span className="text-xs text-muted-foreground ml-2">(25% Kelly)</span>}
                                    </label>
                                    <input
                                        type="range"
                                        min="0.5"
                                        max="5.0"
                                        step="0.1"
                                        value={config.risk_per_trade_pct * 100}
                                        onChange={(e) => setConfig({ ...config, risk_per_trade_pct: parseFloat(e.target.value) / 100 })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                    <p className="text-xs text-muted-foreground mt-2">
                                        Lower risk = safer but slower growth
                                    </p>
                                </div>
                            </div>

                            {/* Entry Filters */}
                            <div className="space-y-4 pt-4 border-t border-white/10">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <Activity className="h-4 w-4 text-primary" />
                                    Entry Filters
                                </h4>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                    {/* Volume Confirmation */}
                                    <Card className={`p-3 cursor-pointer transition-all ${config.require_volume_confirmation ? 'bg-primary/10 border-primary/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, require_volume_confirmation: !config.require_volume_confirmation })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.require_volume_confirmation ? 'border-primary bg-primary' : 'border-white/30'
                                                }`}>
                                                {config.require_volume_confirmation && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium text-sm">Volume Confirmation</p>
                                                <p className="text-xs text-muted-foreground">Require {config.min_volume_multiplier}x avg volume</p>
                                            </div>
                                        </div>
                                    </Card>

                                    {/* Trend Alignment */}
                                    <Card className={`p-3 cursor-pointer transition-all ${config.require_trend_alignment ? 'bg-primary/10 border-primary/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, require_trend_alignment: !config.require_trend_alignment })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.require_trend_alignment ? 'border-primary bg-primary' : 'border-white/30'
                                                }`}>
                                                {config.require_trend_alignment && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium text-sm">Multi-Timeframe Trend</p>
                                                <p className="text-xs text-muted-foreground">Align with {config.trend_timeframe} trend</p>
                                            </div>
                                        </div>
                                    </Card>

                                    {/* RSI Filter */}
                                    <Card className={`p-3 cursor-pointer transition-all ${config.use_rsi_filter ? 'bg-primary/10 border-primary/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, use_rsi_filter: !config.use_rsi_filter })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.use_rsi_filter ? 'border-primary bg-primary' : 'border-white/30'
                                                }`}>
                                                {config.use_rsi_filter && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium text-sm">RSI Range Filter</p>
                                                <p className="text-xs text-muted-foreground">RSI between {config.min_rsi}-{config.max_rsi}</p>
                                            </div>
                                        </div>
                                    </Card>

                                    {/* ADX Filter */}
                                    <Card className={`p-3 cursor-pointer transition-all ${config.use_adx_filter ? 'bg-primary/10 border-primary/30' : 'bg-white/5'}`}
                                        onClick={() => setConfig({ ...config, use_adx_filter: !config.use_adx_filter })}>
                                        <div className="flex items-center gap-3">
                                            <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${config.use_adx_filter ? 'border-primary bg-primary' : 'border-white/30'
                                                }`}>
                                                {config.use_adx_filter && <CheckCircle2 className="h-3 w-3 text-white" />}
                                            </div>
                                            <div>
                                                <p className="font-medium text-sm">Trend Strength (ADX)</p>
                                                <p className="text-xs text-muted-foreground">Minimum ADX: {config.min_adx}</p>
                                            </div>
                                        </div>
                                    </Card>
                                </div>
                            </div>

                            {/* Take Profit Strategy */}
                            <div className="space-y-4 pt-4 border-t border-white/10">
                                <h4 className="text-md font-semibold flex items-center gap-2">
                                    <Zap className="h-4 w-4 text-yellow-500" />
                                    Take Profit Strategy
                                </h4>

                                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                                    {[
                                        { id: 'scaled', name: 'Scaled Exits', desc: '25% @ 1R, 25% @ 2R, 50% @ 3R' },
                                        { id: 'single', name: 'Single Target', desc: '100% at one level' },
                                        { id: 'trailing', name: 'Trailing Only', desc: 'Let profits run' }
                                    ].map((tp) => (
                                        <Card
                                            key={tp.id}
                                            className={`p-3 cursor-pointer transition-all ${config.tp_strategy === tp.id
                                                ? 'ring-2 ring-primary bg-primary/10'
                                                : 'hover:bg-white/5'
                                                }`}
                                            onClick={() => setConfig({ ...config, tp_strategy: tp.id as 'scaled' | 'single' | 'trailing' })}
                                        >
                                            <h5 className="font-semibold text-sm mb-1">{tp.name}</h5>
                                            <p className="text-xs text-muted-foreground">{tp.desc}</p>
                                        </Card>
                                    ))}
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Step 3: Risk Management */}
                    {step === 3 && (
                        <div className="space-y-6">
                            <h3 className="text-lg font-semibold flex items-center gap-2">
                                <Shield className="h-5 w-5 text-yellow-500" />
                                Risk Management
                            </h3>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Max Positions: <span className="text-primary">{config.max_positions}</span>
                                    </label>
                                    <input
                                        type="range"
                                        min="1"
                                        max="5"
                                        value={config.max_positions}
                                        onChange={(e) => setConfig({ ...config, max_positions: parseInt(e.target.value) })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Capital Per Trade: <span className="text-primary">${config.max_capital_per_pair}</span>
                                    </label>
                                    <input
                                        type="range"
                                        min="100"
                                        max="5000"
                                        step="100"
                                        value={config.max_capital_per_pair}
                                        onChange={(e) => setConfig({ ...config, max_capital_per_pair: parseInt(e.target.value) })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Stop Loss Multiplier: <span className="text-primary">{config.stop_multiplier}x</span>
                                    </label>
                                    <input
                                        type="range"
                                        min="1"
                                        max="3"
                                        step="0.5"
                                        value={config.stop_multiplier}
                                        onChange={(e) => setConfig({ ...config, stop_multiplier: parseFloat(e.target.value) })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Trailing Stop: <span className="text-primary">{(config.trailing_stop_pct * 100).toFixed(0)}%</span>
                                    </label>
                                    <input
                                        type="range"
                                        min="0.01"
                                        max="0.10"
                                        step="0.01"
                                        value={config.trailing_stop_pct}
                                        onChange={(e) => setConfig({ ...config, trailing_stop_pct: parseFloat(e.target.value) })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Min Confidence: <span className="text-primary">{config.min_confidence}%</span>
                                    </label>
                                    <input
                                        type="range"
                                        min="20"
                                        max="80"
                                        step="5"
                                        value={config.min_confidence}
                                        onChange={(e) => setConfig({ ...config, min_confidence: parseInt(e.target.value) })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium mb-3">
                                        Check Interval: <span className="text-primary">{config.check_interval}s</span>
                                    </label>
                                    <input
                                        type="range"
                                        min="1"
                                        max="60"
                                        value={config.check_interval}
                                        onChange={(e) => setConfig({ ...config, check_interval: parseInt(e.target.value) })}
                                        className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-primary"
                                    />
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Step 4: Review & Deploy */}
                    {step === 4 && (
                        <div className="space-y-6">
                            <h3 className="text-lg font-semibold">Review Configuration</h3>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <Card className="p-4 bg-white/5">
                                    <p className="text-sm text-muted-foreground mb-1">Strategy</p>
                                    <p className="font-semibold">{strategies.find(s => s.id === config.strategy)?.name}</p>
                                </Card>

                                <Card className="p-4 bg-white/5">
                                    <p className="text-sm text-muted-foreground mb-1">Symbol</p>
                                    <p className="font-semibold">{signal?.symbol || 'N/A'}</p>
                                </Card>

                                <Card className="p-4 bg-white/5">
                                    <p className="text-sm text-muted-foreground mb-1">Max Positions</p>
                                    <p className="font-semibold">{config.max_positions}</p>
                                </Card>

                                <Card className="p-4 bg-white/5">
                                    <p className="text-sm text-muted-foreground mb-1">Capital Per Trade</p>
                                    <p className="font-semibold">${config.max_capital_per_pair}</p>
                                </Card>

                                <Card className="p-4 bg-white/5">
                                    <p className="text-sm text-muted-foreground mb-1">Trading Mode</p>
                                    <Badge variant={config.trading_enabled ? 'buy' : 'neutral'}>
                                        {config.trading_enabled ? 'Live Trading' : 'Paper Trading'}
                                    </Badge>
                                </Card>

                                <Card className="p-4 bg-white/5">
                                    <p className="text-sm text-muted-foreground mb-1">Environment</p>
                                    <Badge variant={config.sandbox_mode ? 'neutral' : 'destructive'}>
                                        {config.sandbox_mode ? 'Sandbox' : 'Production'}
                                    </Badge>
                                </Card>
                            </div>

                            {!config.trading_enabled && (
                                <Card className="p-4 bg-yellow-500/10 border-yellow-500/30">
                                    <div className="flex gap-3">
                                        <AlertCircle className="h-5 w-5 text-yellow-500 flex-shrink-0 mt-0.5" />
                                        <div>
                                            <p className="font-medium text-yellow-500">Paper Trading Mode</p>
                                            <p className="text-sm text-muted-foreground mt-1">
                                                Bot will simulate trades without executing real orders. Enable "Trading Enabled" for live trading.
                                            </p>
                                        </div>
                                    </div>
                                </Card>
                            )}
                        </div>
                    )}
                </div>

                {/* Footer Actions */}
                <div className="sticky bottom-0 bg-background/95 backdrop-blur-sm border-t border-white/10 p-6 flex justify-between">
                    <Button
                        variant="secondary"
                        onClick={() => step > 1 ? setStep(step - 1) : onClose()}
                    >
                        {step === 1 ? 'Cancel' : 'Back'}
                    </Button>

                    {step < 2 ? (
                        <Button onClick={() => setStep(step + 1)}>
                            Next Step
                        </Button>
                    ) : (
                        <Button
                            onClick={handleDeploy}
                            className="shadow-lg shadow-primary/25"
                            disabled={deploying}
                        >
                            <Play className="mr-2 h-4 w-4" />
                            {deploying ? 'Deploying...' : 'Deploy Bot'}
                        </Button>
                    )}
                </div>
            </Card>
        </div>
    );
}
