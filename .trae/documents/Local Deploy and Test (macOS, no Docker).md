## Prerequisites
- Python 3.11 installed (via python.org or Homebrew)
- Node.js 18+ (only if you want the website; otherwise skip frontend steps)
- Project path: `/Users/daniel/crypto-signals-saas`

## Backend: Run API Locally
1. Create and activate a virtual environment
- `cd backend`
- `python3 -m venv .venv`
- `source .venv/bin/activate`

2. Install dependencies
- `pip install -r requirements.txt`

3. Configure environment
- Copy `backend/.env.example` to `backend/.env`
- Set `DATABASE_URL=sqlite:///./cryptosignals.db`
- Set a strong `SECRET_KEY` (generate via `python -c 'import secrets; print(secrets.token_hex(32))'`)
- Optionally add `SANDBOX=True` to enable synthetic market data (offline testing)

4. Initialize database
- `python init_db.py`

5. Seed a test user
- `python create_test_user.py`

6. Start the API
- `uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`

7. Verify
- Open `http://localhost:8000/health` → should return `{"status":"healthy"}`
- Open `http://localhost:8000/docs` and test endpoints:
  - `POST /api/v1/auth/login` with `username=test@example.com`, `password=test123456`
  - `POST /api/v1/signals/generate/BTCUSDT`
  - `GET /api/v1/signals`
  - `GET /api/v1/signals/klines?symbol=BTCUSDT&interval=1h&limit=50`

## Frontend (Optional Website)
1. Scaffold a minimal Next.js app (if not already present)
- From repo root: `npx create-next-app@latest frontend --ts --eslint --tailwind --app`

2. Wire API client
- Create `.env.local` in `frontend` with `NEXT_PUBLIC_API_URL=http://localhost:8000`

3. Run the site
- `cd frontend`
- `npm install`
- `npm run dev -p 3000`
- Open `http://localhost:3000`

## Troubleshooting
- Port conflicts: if `3000`/`8000` are busy, use `-p 3001` for frontend or `--port 8001` for API and update the URLs accordingly
- Python deps: if an import error appears (e.g., xgboost), enable `SANDBOX=True` and proceed; training is not required for testing the API
- CORS: backend allows `http://localhost:3000`; if you use another port, add it to CORS in `app/main.py`

## Next Step
- Confirm, and I will execute these steps for you inside the IDE (create venv, install deps, set up `.env`, start the API, seed test data, and run the optional frontend).