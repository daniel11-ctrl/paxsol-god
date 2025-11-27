"use client"
import { Search, RefreshCw, Filter } from "lucide-react"
import { Input } from "./ui/input"
import { Select } from "./ui/select"
import { Button } from "./ui/button"

export default function Controls({ symbol, setSymbol, sort, setSort, onGenerate, autoRefresh, setAutoRefresh, onLoadMore, strategy, setStrategy, onStartBot }: {
  symbol: string
  setSymbol: (v: string) => void
  sort: string
  setSort: (v: string) => void
  onGenerate: () => void
  autoRefresh: boolean
  setAutoRefresh: (v: boolean) => void
  onLoadMore: () => void
  strategy: string
  setStrategy: (v: string) => void
  onStartBot: () => void
}) {
  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-3">
        {/* Search */}
        <div className="relative w-full md:w-64">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            placeholder="Search Symbol..."
            className="pl-9 bg-secondary/50 border-white/10 focus-visible:ring-primary/50"
          />
        </div>

        {/* Filters */}
        <div className="flex items-center gap-2 flex-1">
          <div className="relative w-48">
            <Filter className="absolute left-3 top-1/2 h-3 w-3 -translate-y-1/2 text-muted-foreground z-10 pointer-events-none" />
            <Select
              value={sort}
              onChange={(e) => setSort(e.target.value)}
              className="pl-8 bg-secondary/50 border-white/10 text-muted-foreground focus:ring-primary/50"
            >
              <option value="created">Newest First</option>
              <option value="confidence">Highest Confidence</option>
              <option value="risk">Lowest Risk</option>
            </Select>
          </div>

          <div className="w-40">
            <Select
              value={strategy}
              onChange={(e) => setStrategy(e.target.value)}
              className="bg-secondary/50 border-white/10 text-muted-foreground focus:ring-primary/50"
            >
              <option value="ml">ML Strategy</option>
              <option value="momentum">Momentum</option>
              <option value="mean_reversion">Mean Reversion</option>
            </Select>
          </div>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-2 ml-auto">
          <Button
            variant={autoRefresh ? "default" : "outline"}
            size="sm"
            onClick={() => setAutoRefresh(!autoRefresh)}
            className={autoRefresh ? "bg-primary/10 text-primary border-primary/30 hover:bg-primary/20" : "bg-secondary/50 border-white/10 text-muted-foreground hover:bg-white/5 hover:text-white"}
          >
            <RefreshCw className={`mr-2 h-3 w-3 ${autoRefresh ? "animate-spin" : ""}`} />
            {autoRefresh ? "Auto-Refresh On" : "Auto-Refresh Off"}
          </Button>
        </div>
      </div>
    </div>
  )
}