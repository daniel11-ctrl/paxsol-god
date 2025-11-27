# Technical Architecture - Detailed Design

## 1. System Components

### 1.1 Signal Generation Service
**Purpose**: Core engine that generates trading signals

**Responsibilities**:
- Collect real-time market data
- Calculate technical indicators
- Run ML models for predictions
- Generate buy/sell signals with risk scores
- Store signals in database

**Technology**:
- Python FastAPI
- Celery workers for async processing
- Redis for caching and task queue
- TA-Lib for technical indicators
- TensorFlow/PyTorch for ML models

**Key Modules**:
```
signal_generator/
├── data_collectors/
│   ├── price_collector.py      # Fetch prices from exchanges
│   ├── onchain_collector.py    # Fetch on-chain metrics
│   └── sentiment_collector.py  # Fetch social media sentiment
├── indicators/
│   ├── technical.py            # RSI, MACD, Bollinger, etc.
│   ├── volume.py               # Volume indicators
│   └── trend.py                # Trend indicators
├── features.py                 # Order book microstructure + feature engineering
├── ml_models/
│   ├── price_predictor.py      # LSTM/Transformer models
│   ├── pattern_detector.py     # CNN for patterns
│   └── classifier.py           # Buy/sell/hold classifier
├── models/
│   └── trade_model.py          # Gradient boosting classifier with walk-forward validation
├── backtester.py               # Walk-forward analysis & slippage-aware backtesting
├── risk.py                     # Kelly criterion and profit ratio helpers
├── signal_engine.py            # Main signal generation logic
└── risk_calculator.py          # Risk scoring
```

### 1.2 API Service
**Purpose**: RESTful API and WebSocket server

**Endpoints**:
- `GET /api/v1/signals` - List signals with filters
- `GET /api/v1/signals/{id}` - Get signal details
- `GET /api/v1/portfolio` - User portfolio
- `POST /api/v1/positions` - Create position
- `GET /api/v1/analytics` - Performance metrics
- `WS /ws/signals` - Real-time signal stream

**Technology**:
- FastAPI with async/await
- WebSocket support
- JWT authentication
- Rate limiting
- API versioning

### 1.3 Frontend Application
**Purpose**: User-facing web application

**Technology**:
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- shadcn/ui components
- React Query for data fetching
- Zustand for state management

**Key Pages**:
- `/` - Dashboard
- `/signals` - Signal feed
- `/portfolio` - Portfolio tracker
- `/analytics` - Performance analytics
- `/settings` - User settings

### 1.4 Data Pipeline
**Purpose**: ETL pipeline for data processing

**Components**:
1. **Data Ingestion**: Collect from multiple sources
2. **Data Transformation**: Clean, normalize, aggregate
3. **Data Storage**: Store in TimescaleDB
4. **Data Serving**: Serve to signal generator

**Technology**:
- Apache Airflow or Prefect for orchestration
- Pandas/Polars for data processing
- TimescaleDB for time-series storage

## 2. Database Schema

### 2.1 PostgreSQL Tables

```sql
-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    subscription_tier VARCHAR(50) DEFAULT 'free',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Signals
CREATE TABLE signals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    symbol VARCHAR(20) NOT NULL,
    signal_type VARCHAR(10) NOT NULL, -- BUY, SELL
    confidence DECIMAL(5,2) NOT NULL,
    risk_score INTEGER NOT NULL,
    entry_price DECIMAL(20,8),
    stop_loss DECIMAL(20,8),
    take_profit JSONB,
    reasoning TEXT,
    indicators JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- User Positions
CREATE TABLE positions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    signal_id UUID REFERENCES signals(id),
    symbol VARCHAR(20) NOT NULL,
    entry_price DECIMAL(20,8) NOT NULL,
    quantity DECIMAL(20,8) NOT NULL,
    stop_loss DECIMAL(20,8),
    take_profit DECIMAL(20,8),
    status VARCHAR(20) DEFAULT 'open', -- open, closed
    pnl DECIMAL(20,8),
    closed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Signal Performance
CREATE TABLE signal_performance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    signal_id UUID REFERENCES signals(id),
    actual_entry DECIMAL(20,8),
    actual_exit DECIMAL(20,8),
    return_percentage DECIMAL(10,4),
    hit_take_profit BOOLEAN,
    hit_stop_loss BOOLEAN,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.2 TimescaleDB Hypertables

```sql
-- Price data
CREATE TABLE price_data (
    time TIMESTAMPTZ NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    exchange VARCHAR(50) NOT NULL,
    open DECIMAL(20,8),
    high DECIMAL(20,8),
    low DECIMAL(20,8),
    close DECIMAL(20,8),
    volume DECIMAL(20,8)
);

SELECT create_hypertable('price_data', 'time');

-- Create indexes
CREATE INDEX idx_price_data_symbol_time ON price_data (symbol, time DESC);
```

## 3. Signal Generation Algorithm

### 3.1 Signal Generation Flow

```python
async def generate_signal(symbol: str) -> Signal:
    # 1. Collect data
    price_data = await collect_price_data(symbol, timeframe='1h', limit=200)
    onchain_data = await collect_onchain_data(symbol)
    sentiment_data = await collect_sentiment_data(symbol)
    
    # 2. Calculate indicators
    indicators = calculate_indicators(price_data)
    
    # 3. Run ML models
    ml_prediction = await ml_model.predict(price_data)
    
    # 4. Combine signals
    technical_signal = analyze_technical(indicators)
    onchain_signal = analyze_onchain(onchain_data)
    sentiment_signal = analyze_sentiment(sentiment_data)
    
    # 5. Generate final signal
    signal = combine_signals(
        technical_signal,
        onchain_signal,
        sentiment_signal,
        ml_prediction
    )
    
    # 6. Calculate risk
    risk_score = calculate_risk(symbol, price_data, signal)
    
    # 7. Generate entry/exit points
    entry, stop_loss, take_profit = calculate_levels(
        price_data, signal, risk_score
    )
    
    return Signal(
        symbol=symbol,
        type=signal.type,
        confidence=signal.confidence,
        risk_score=risk_score,
        entry_price=entry,
        stop_loss=stop_loss,
        take_profit=take_profit,
        reasoning=generate_reasoning(signal, indicators)
    )
```

### 3.2 Risk Calculation

```python
def calculate_risk(symbol: str, price_data: pd.DataFrame, signal: Signal) -> int:
    # Factors:
    # 1. Volatility (ATR)
    atr = calculate_atr(price_data)
    volatility_score = min(10, (atr / price_data['close'].iloc[-1]) * 100)
    
    # 2. Liquidity (24h volume)
    volume_24h = get_24h_volume(symbol)
    liquidity_score = 10 - min(10, volume_24h / 1000000)  # Normalize
    
    # 3. Market conditions
    market_trend = determine_market_trend(price_data)
    market_score = 5 if market_trend == 'bullish' else 7
    
    # 4. Signal confidence
    confidence_score = 10 - (signal.confidence / 10)
    
    # Weighted average
    risk_score = (
        volatility_score * 0.3 +
        liquidity_score * 0.2 +
        market_score * 0.3 +
        confidence_score * 0.2
    )
    
    return int(round(risk_score))
```

## 4. Real-time Data Flow

### 4.1 WebSocket Architecture

```
Exchange APIs → Data Collector → Redis Stream → Signal Generator
                                              ↓
                                    PostgreSQL + TimescaleDB
                                              ↓
                                    WebSocket Server → Clients
```

### 4.2 WebSocket Message Format

```json
{
  "type": "signal",
  "data": {
    "signal_id": "BTC-2024-01-15-143022",
    "symbol": "BTC/USDT",
    "type": "BUY",
    "confidence": 85,
    "risk_score": 4,
    "entry_price": 42500,
    "timestamp": "2024-01-15T14:30:22Z"
  }
}
```

## 5. ML Model Architecture

### 5.1 Price Prediction Model (LSTM)

```python
class PricePredictor(nn.Module):
    def __init__(self, input_size=50, hidden_size=128, num_layers=2):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)
        
    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        prediction = self.fc(lstm_out[:, -1, :])
        return prediction
```

### 5.2 Pattern Detection Model (CNN)

```python
class PatternDetector(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 32, kernel_size=3)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3)
        self.fc = nn.Linear(64 * 10 * 10, 3)  # 3 classes: buy, sell, hold
        
    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.relu(self.conv2(x))
        x = x.view(x.size(0), -1)
        x = self.fc(x)
        return x
```

## 6. Deployment Architecture

### 6.1 Container Structure

```
docker-compose.yml
├── api-service (FastAPI)
├── signal-generator (Celery workers)
├── frontend (Next.js)
├── postgresql
├── timescaledb
├── redis
└── nginx (reverse proxy)
```

### 6.2 Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: signal-generator
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: signal-generator
        image: crypto-signals/signal-generator:latest
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
```

## 7. Monitoring & Observability

### 7.1 Metrics to Monitor
- Signal generation rate
- API response times
- Database query performance
- ML model inference time
- WebSocket connection count
- Error rates

### 7.2 Logging Strategy
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR
- Centralized logging with ELK stack
- Log retention: 30 days

### 7.3 Alerting
- Signal generation failures
- API downtime
- Database connection issues
- High error rates
- Resource exhaustion

## 8. Security Considerations

### 8.1 Authentication & Authorization
- JWT tokens for API authentication
- Refresh token rotation
- Role-based access control (RBAC)
- API key management for programmatic access

### 8.2 Data Protection
- Encrypt sensitive data at rest
- TLS/SSL for data in transit
- Secure API key storage
- Regular security audits

### 8.3 Rate Limiting
- Per-user rate limits
- Per-IP rate limits
- Tier-based limits (free vs paid)

## 9. Scalability Considerations

### 9.1 Horizontal Scaling
- Stateless API services
- Multiple Celery workers
- Load balancer for API
- Database read replicas

### 9.2 Caching Strategy
- Redis for frequently accessed data
- Cache signal results
- Cache user sessions
- Cache market data

### 9.3 Database Optimization
- Indexes on frequently queried columns
- Partitioning for time-series data
- Connection pooling
- Query optimization

