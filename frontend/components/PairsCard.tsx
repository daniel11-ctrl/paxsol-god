import { Card } from '@/components/ui/card';

interface CointegratedPair {
    symbol_a: string;
    symbol_b: string;
    p_value: number;
    beta: number;
}

interface PairsCardProps {
    pair: CointegratedPair;
    isSelected: boolean;
    onClick: () => void;
}

export default function PairsCard({ pair, isSelected, onClick }: PairsCardProps) {
    return (
        <Card
            className={`p-4 cursor-pointer transition-all hover:shadow-lg ${isSelected ? 'ring-2 ring-primary bg-primary/5' : ''
                }`}
            onClick={onClick}
        >
            <div className="flex justify-between items-center">
                <div>
                    <p className="font-semibold">{pair.symbol_a} / {pair.symbol_b}</p>
                    <p className="text-xs text-muted-foreground">
                        p-value: {pair.p_value.toFixed(4)}
                    </p>
                </div>
                <div className="text-right">
                    <p className="text-sm font-medium">β: {pair.beta.toFixed(3)}</p>
                    <div className={`text-xs px-2 py-1 rounded ${pair.p_value < 0.01 ? 'bg-green-500/20 text-green-500' :
                            pair.p_value < 0.05 ? 'bg-yellow-500/20 text-yellow-500' :
                                'bg-gray-500/20 text-gray-500'
                        }`}>
                        {pair.p_value < 0.01 ? 'Strong' : pair.p_value < 0.05 ? 'Moderate' : 'Weak'}
                    </div>
                </div>
            </div>
        </Card>
    );
}
