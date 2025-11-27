## Root Causes
- Backend tables likely not created; signal queries can fail or return empty. Evidence: No startup DB init in `backend/app/main.py:12–19`; init script exists in `backend/init_db.py:9–15` but not used.
- Frontend fetches `GET /api/v1/signals` and shows skeleton then empty-state; if the API errors or returns empty, page appears blank-ish with few elements. Evidence: `frontend/app/signals/page.tsx:19–21,44–49`.
- Connectivity is correct (CORS allows `http://localhost:3000`), but base URL must match the running backend. Evidence: `backend/app/main.py:13–19`; `frontend/lib/api.ts:3–5`; `.env.local:1`.

## Changes (Backend)
- Add a FastAPI startup hook to initialize DB tables and seed sandbox data:
  - Create tables via `Base.metadata.create_all(bind=engine)` using `backend/app/models/database.py:11–15`.
  - If `settings.SANDBOX` and DB has no users/signals, seed:
    - User `test@example.com` / `test123456` via `AuthService.create_user` (`backend/app/api/v1/auth.py:34–56`).
    - 5 sample signals using `SignalService.generate_and_save_signal("BTCUSDT")` etc. (`backend/app/services/signal_service.py:22–50`).
  - Implement in `backend/app/main.py` with `@app.on_event("startup")`.

## Changes (Frontend)
- Ensure API base URL is correct and visible to the browser:
  - Keep `NEXT_PUBLIC_API_URL` set to `http://localhost:8000` (`frontend/.env.local:1`), or switch to `http://127.0.0.1:8000` if localhost resolution is inconsistent.
- Improve empty-state visibility on Signals page:
  - When `sorted.length === 0`, show an action button to generate sample signals (uses existing `onGenerate`).
  - Keep existing error toast on failures (`frontend/app/signals/page.tsx:19`).
- No auth gating; UI components already use `'use client'` and should render (`SiteHeader`, `Toast`, `Controls`, `SignalCard`, `Chart`). Evidence:
  - Header `frontend/components/SiteHeader.tsx:7–19`
  - Toast `frontend/components/Toast.tsx:12–16`
  - Controls `frontend/components/Controls.tsx:13–25`
  - Chart `frontend/components/Chart.tsx:10–23,27–32`

## Connectivity Checks
- CORS already includes `http://localhost:3000` and `http://127.0.0.1:3000` (`backend/app/main.py:13–19`).
- Signals endpoints exist and are public:
  - `GET /api/v1/signals` (`backend/app/api/v1/signals.py:36–46`)
  - `POST /api/v1/signals/generate/{symbol}` (`backend/app/api/v1/signals.py:89–101`)
  - `GET /api/v1/signals/klines` (`backend/app/api/v1/signals.py:61–86`)

## Verification
- Start backend; confirm `GET http://localhost:8000/health` returns `{ "status": "healthy" }` (`backend/app/main.py:36–38`).
- Visit frontend at `http://localhost:3000` → auto-redirects to `/signals` (`frontend/app/page.tsx:4`).
- On `/signals`:
  - See header and controls.
  - If empty, click Generate to create signals; list populates.
  - Open a signal → charts and details render; TradingView loads (`frontend/components/TradingViewChart.tsx:7–31`).

## Execution Steps (Once Approved)
1. Implement startup DB init and sandbox seeding in `backend/app/main.py`.
2. Optionally set `NEXT_PUBLIC_API_URL` to `http://127.0.0.1:8000` for consistency.
3. Update the Signals page empty-state to include a Generate button.
4. Run backend and frontend, then validate flows end-to-end.