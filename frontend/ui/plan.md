# Crypto Signals UI Strategy

## 1. Product & User Context
- **Primary persona:** Active crypto swing/day traders who rely on actionable signals but want transparency into model-derived metrics (probability, Kelly sizing, indicator drivers).
- **Secondary persona:** Portfolio/risk managers validating signal quality via aggregated stats (profit factor, drawdowns).
- **Usage moments:**
  1. Check latest signals across watchlist instruments.
  2. Dive into an individual signal to review underlying rationale and sizing.
  3. Trigger fresh signal generation for a symbol and monitor outcome history.
  4. Review performance dashboards (walk-forward metrics, hit ratios).

## 2. Competitive Inspiration
- **Coinalyze / TradingLite:** Dense order-book + heatmap visuals; highlight key price levels and sentiment.
- **QuantConnect / Numerai:** Emphasize model confidence bands, out-of-sample validation, and reporting.
- **Stoic / Bitsgap:** Provide simple signal summaries with risk/allocations and clear call-to-action buttons.

Key insights:
- Surface probability + risk sizing side-by-side to reduce cognitive load.
- Include quick filters, watchlists, and recently generated signals.
- Provide transparency artifacts (feature contributions, walk-forward metrics).

## 3. Information Architecture
```
Dashboard (default)
 ├─ Signal Feed (list)
 │   ├─ Symbol quick filters
 │   ├─ Signal cards (probability, Kelly stake, reasons, indicators)
 │   └─ Actions: Generate signal, view detail
 ├─ Performance Snapshot
 │   ├─ Profit factor trend (sparkline)
 │   ├─ Max drawdown & total return badges
 │   └─ Walk-forward summary (table)
 └─ Liquidity & Order Book Insights (optional future heatmap widget)

Signal Detail (modal / page)
 ├─ Summary (win probability, Kelly stake, reward:risk)
 ├─ Feature attributions (top drivers)
 ├─ Order book snapshot (microprice, slope, imbalance)
 ├─ Indicator values (RSI, MACD, VWAP, etc.)
 └─ Execution plan (entry, stop, take-profit ladder)

Settings / Strategy Sandbox (future)
 ├─ Model version selector
 ├─ Walk-forward configuration presets
 ├─ Alert preferences
```

## 4. Component Roadmap
1. **Header / Nav**
   - Add navigation tabs for Dashboard, Performance, Settings.
   - Include environment badge (Sandbox / Prod) and user avatar dropdown.
2. **Signal Feed Enhancements (in-progress)**
   - Already exposing probability, Kelly, reward:risk, indicators, feature snapshot.
   - Add status badges (new, updated).
   - Add refresh interval indicator and manual refresh button.
3. **Signal Detail Modal**
   - Trigger via "View details" button on each card.
   - Sections: overview metrics, order book chart (mini depth histogram), time-series of price vs microprice.
4. **Performance Dashboard**
   - Use lightweight charts (e.g., `recharts` or `nivo`) to plot:
     - Equity curve from walk-forward predictions.
     - Profit factor per fold.
     - Distribution of kelly fractions.
   - Table of latest walk-forward runs with metrics/links to CSV.
5. **Watchlist & Generation Panel**
   - Pin a watchlist with toggles to auto-refresh signals.
   - Provide bulk generation (queue multiple symbols).
6. **Notifications / Alerts**
   - Toasts for successful signal generation or API failures.
7. **Auth flows**
   - Polish login/register pages to align with dashboard styling.

## 5. Visual Design Notes
- **Palette:** Stay within current Tailwind neutrals + blues/greens; introduce accent for risk signals (e.g., amber).
- **Typography:** Use `font-semibold` for key metrics; pair with small uppercase labels.
- **Iconography:** Continue using `lucide-react` icons for consistency.
- **Layout:** 12-column grid, responsive down to mobile with stacked cards and collapsible filters.

## 6. Technical TODOs (Frontend)
- [ ] Extend React Query cache keys to incorporate pagination/filters.
- [ ] Add loading skeletons for cards.
- [ ] Implement modal component (can leverage `@headlessui/react` dialog).
- [ ] Integrate chart library (choose between `recharts` or `visx` depending on bundle size).
- [ ] Wire performance endpoints once backend walk-forward reporting API is ready.
- [ ] Add `.env` support for sandbox API base URL (`NEXT_PUBLIC_API_URL`).
- [ ] Include error boundary & retry for signal fetching.

## 7. Backend/API Considerations for UI
- Provide endpoints for:
  - Walk-forward aggregate metrics (`GET /api/v1/performance/walkforward`).
  - Historical signals per symbol with pagination.
  - Order book snapshots for detail view (if not already returned).
- Ensure CORS configuration allows local frontend host.

## 8. Next Steps
1. Finalize UX wireframes (Figma) using structure above.
2. Implement Signal Detail modal & enhanced feed (current sprint).
3. Build performance dashboard once backend reporting endpoints exist.
4. Conduct sandbox usability walkthrough with traders; iterate on metrics display clarity.

