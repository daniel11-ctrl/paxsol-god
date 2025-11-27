# Project Structure & Implementation Guide

## Recommended Project Structure

```
crypto-signals-saas/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application
│   │   ├── config.py               # Configuration
│   │   ├── dependencies.py         # Dependency injection
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── signals.py      # Signal endpoints
│   │   │   │   ├── portfolio.py    # Portfolio endpoints
│   │   │   │   ├── analytics.py    # Analytics endpoints
│   │   │   │   └── auth.py         # Authentication
│   │   │   └── websocket.py        # WebSocket handlers
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py             # User model
│   │   │   ├── signal.py           # Signal model
│   │   │   ├── position.py         # Position model
│   │   │   └── database.py         # Database setup
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── signal_service.py   # Signal business logic
│   │   │   ├── portfolio_service.py
│   │   │   ├── analytics_service.py
│   │   │   └── auth_service.py
│   │   │
│   │   ├── signal_generator/
│   │   │   ├── __init__.py
│   │   │   ├── engine.py           # Main signal engine
│   │   │   ├── data_collectors/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── price_collector.py
│   │   │   │   ├── onchain_collector.py
│   │   │   │   └── sentiment_collector.py
│   │   │   ├── indicators/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── technical.py
│   │   │   │   ├── volume.py
│   │   │   │   └── trend.py
│   │   │   ├── ml_models/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── price_predictor.py
│   │   │   │   ├── pattern_detector.py
│   │   │   │   └── classifier.py
│   │   │   └── risk_calculator.py
│   │   │
│   │   └── tasks/
│   │       ├── __init__.py
│   │       ├── generate_signals.py # Celery task
│   │       └── update_prices.py
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_api/
│   │   ├── test_services/
│   │   └── test_signal_generator/
│   │
│   ├── alembic/                    # Database migrations
│   ├── requirements.txt
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── frontend/
│   ├── app/                        # Next.js App Router
│   │   ├── layout.tsx
│   │   ├── page.tsx                # Dashboard
│   │   ├── signals/
│   │   │   └── page.tsx
│   │   ├── portfolio/
│   │   │   └── page.tsx
│   │   ├── analytics/
│   │   │   └── page.tsx
│   │   └── settings/
│   │       └── page.tsx
│   │
│   ├── components/
│   │   ├── ui/                     # shadcn/ui components
│   │   ├── signals/
│   │   │   ├── SignalCard.tsx
│   │   │   ├── SignalFeed.tsx
│   │   │   └── SignalFilters.tsx
│   │   ├── portfolio/
│   │   │   ├── PortfolioSummary.tsx
│   │   │   └── PositionList.tsx
│   │   ├── charts/
│   │   │   └── PriceChart.tsx
│   │   └── layout/
│   │       ├── Header.tsx
│   │       ├── Sidebar.tsx
│   │       └── Footer.tsx
│   │
│   ├── lib/
│   │   ├── api.ts                  # API client
│   │   ├── websocket.ts            # WebSocket client
│   │   └── utils.ts
│   │
│   ├── hooks/
│   │   ├── useSignals.ts
│   │   ├── usePortfolio.ts
│   │   └── useWebSocket.ts
│   │
│   ├── store/                      # Zustand stores
│   │   ├── signalStore.ts
│   │   └── userStore.ts
│   │
│   ├── types/
│   │   └── index.ts                # TypeScript types
│   │
│   ├── public/
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── next.config.js
│
├── ml-models/
│   ├── training/
│   │   ├── train_price_predictor.py
│   │   ├── train_pattern_detector.py
│   │   └── train_classifier.py
│   ├── notebooks/
│   │   ├── data_exploration.ipynb
│   │   └── model_experiments.ipynb
│   └── models/                     # Trained models
│       ├── price_predictor.pkl
│       └── pattern_detector.pkl
│
├── infrastructure/
│   ├── docker/
│   │   ├── Dockerfile.api
│   │   ├── Dockerfile.frontend
│   │   └── Dockerfile.worker
│   ├── kubernetes/
│   │   ├── api-deployment.yaml
│   │   ├── worker-deployment.yaml
│   │   └── ingress.yaml
│   └── terraform/                  # Infrastructure as code
│       ├── main.tf
│       └── variables.tf
│
├── docs/
│   ├── api.md                      # API documentation
│   ├── deployment.md
│   └── development.md
│
├── scripts/
│   ├── setup.sh
│   ├── migrate.sh
│   └── seed_data.py
│
├── .env.example
├── .gitignore
├── README.md
└── docker-compose.yml
```

## Key Files to Create First

### 1. Backend - FastAPI Main Application

**File**: `backend/app/main.py`
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import signals, portfolio, analytics, auth
from app.api import websocket

app = FastAPI(title="Crypto Signals API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(signals.router, prefix="/api/v1/signals", tags=["signals"])
app.include_router(portfolio.router, prefix="/api/v1/portfolio", tags=["portfolio"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(websocket.router, prefix="/ws", tags=["websocket"])

@app.get("/")
async def root():
    return {"message": "Crypto Signals API"}
```

### 2. Frontend - Next.js Configuration

**File**: `frontend/package.json`
```json
{
  "name": "crypto-signals-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "next": "14.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@tanstack/react-query": "^5.0.0",
    "zustand": "^4.4.0",
    "tailwindcss": "^3.3.0",
    "recharts": "^2.8.0"
  }
}
```

### 3. Docker Compose

**File**: `docker-compose.yml`
```yaml
version: '3.8'

services:
  postgres:
    image: timescale/timescaledb:latest-pg15
    environment:
      POSTGRES_DB: cryptosignals
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/cryptosignals
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis

  worker:
    build: ./backend
    command: celery -A app.tasks.celery_app worker --loglevel=info
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/cryptosignals
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
    depends_on:
      - api

volumes:
  postgres_data:
```

## Development Workflow

### Phase 1: Setup (Week 1)
1. Initialize Git repository
2. Set up backend project structure
3. Set up frontend project structure
4. Configure Docker and docker-compose
5. Set up database schema
6. Create basic API endpoints

### Phase 2: Core Features (Weeks 2-4)
1. Implement price data collection
2. Build technical indicator calculator
3. Create basic signal generation logic
4. Build user authentication
5. Create dashboard UI
6. Implement signal feed

### Phase 3: Advanced Features (Weeks 5-8)
1. Integrate ML models
2. Add on-chain data collection
3. Implement sentiment analysis
4. Build portfolio tracking
5. Add analytics dashboard
6. Implement WebSocket for real-time updates

### Phase 4: Polish & Deploy (Weeks 9-12)
1. Add comprehensive testing
2. Optimize performance
3. Set up monitoring
4. Deploy to production
5. Gather user feedback
6. Iterate and improve

## Technology Setup Commands

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy alembic psycopg2-binary redis celery ta-lib pandas numpy scikit-learn
```

### Frontend Setup
```bash
cd frontend
npx create-next-app@latest . --typescript --tailwind --app
npm install @tanstack/react-query zustand recharts
```

### Database Setup
```bash
# Run migrations
cd backend
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## Testing Strategy

### Backend Tests
- Unit tests for signal generation logic
- Integration tests for API endpoints
- Performance tests for ML models
- Load tests for WebSocket connections

### Frontend Tests
- Component tests with React Testing Library
- E2E tests with Playwright
- Visual regression tests

## Deployment Checklist

- [ ] Set up production database
- [ ] Configure environment variables
- [ ] Set up CI/CD pipeline
- [ ] Configure monitoring and alerting
- [ ] Set up SSL certificates
- [ ] Configure CDN
- [ ] Set up backup strategy
- [ ] Load testing
- [ ] Security audit
- [ ] Documentation

