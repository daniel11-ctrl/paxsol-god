# Crypto Signals SaaS - MVP Setup Guide

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Git

### 1. Start the Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Redis (port 6379)
- Backend API (port 8000)
- Frontend (port 3000)

### 2. Set Up Database

```bash
# Enter the backend container
docker-compose exec backend bash

# Initialize Alembic (if not already done)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Run migrations
alembic upgrade head
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Development Setup (Without Docker)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your settings

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set environment variables
# Create .env.local with:
# NEXT_PUBLIC_API_URL=http://localhost:8000

# Start development server
npm run dev
```

## Usage

### 1. Register/Login
- Go to http://localhost:3000
- Click "Sign Up" to create an account
- Or login if you already have an account

### 2. Generate Signals
- On the dashboard, you'll see quick action buttons for popular symbols
- Click "Generate BTCUSDT" (or any other symbol) to create a signal
- The signal will appear in the feed below

### 3. View Signals
- Signals are displayed in cards showing:
  - Symbol and signal type (BUY/SELL)
  - Confidence level
  - Entry price, stop loss, take profit
  - Risk score
  - Technical indicators (RSI, MACD, etc.)

### 4. Filter Signals
- Use the search box to filter by symbol
- Press Enter to apply the filter

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user

### Signals
- `GET /api/v1/signals` - Get signals (query params: `limit`, `symbol`)
- `GET /api/v1/signals/{id}` - Get specific signal
- `POST /api/v1/signals/generate/{symbol}` - Generate new signal

## Supported Symbols

The MVP supports any symbol available on Binance. Common examples:
- BTCUSDT (Bitcoin)
- ETHUSDT (Ethereum)
- BNBUSDT (Binance Coin)
- SOLUSDT (Solana)
- ADAUSDT (Cardano)

## Signal Generation

Signals are generated using:
- **RSI (Relative Strength Index)**: Identifies overbought/oversold conditions
- **MACD**: Detects trend changes
- **Moving Averages**: SMA 20 and SMA 50 for trend analysis
- **Bollinger Bands**: Volatility and price extremes

The engine combines these indicators to generate BUY or SELL signals with:
- Confidence score (0-100%)
- Risk score (1-10)
- Entry price
- Stop loss
- Take profit levels

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running: `docker-compose ps`
- Check database URL in `.env` file
- Verify migrations ran successfully

### API Not Responding
- Check backend logs: `docker-compose logs backend`
- Verify backend is running on port 8000
- Check CORS settings if accessing from different origin

### Frontend Not Loading
- Check frontend logs: `docker-compose logs frontend`
- Verify `NEXT_PUBLIC_API_URL` is set correctly
- Clear browser cache

## Next Steps

This MVP includes:
- ✅ User authentication
- ✅ Signal generation with technical indicators
- ✅ Signal feed UI
- ✅ Basic filtering

Future enhancements:
- Real-time WebSocket updates
- Portfolio tracking
- Performance analytics
- Machine learning models
- On-chain analysis
- Mobile app

## Support

For issues or questions, check the main documentation files:
- `crypto-signals-saas-plan.md` - Complete platform plan
- `technical-architecture.md` - Technical details
- `implementation-roadmap.md` - Development roadmap

