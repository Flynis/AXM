# 📡 API Reference

Complete reference for the Trading Bot Status Dashboard API endpoints.

## Base URL

```
http://localhost:5000
```

## Authentication

Currently no authentication required. Consider adding for production use.

---

## Endpoints

### 1. Get Bot Status

Get comprehensive bot status including position, risk, and configuration.

**Endpoint:** `GET /api/status`

**Response:**
```json
{
  "timestamp": "2025-01-04T10:30:45.123456",
  "running": true,
  "emergency_stop": false,
  "symbol": "BTC/USDT",
  "direction": "long",
  "current_price": 110750.50,
  "position": {
    "size_contracts": 0.025,
    "size_usd": 2768.76,
    "entry_price": 110520.00,
    "pnl": 5.76,
    "pnl_percentage": 0.21
  },
  "configuration": {
    "leverage": 125,
    "margin_type": "cross",
    "timeframes": {
      "primary_entry": "15m",
      "early_entry": "5m",
      "stop_loss_primary": "30m",
      "stop_loss_early": "5m"
    },
    "thresholds": {
      "early_entry_percent": 0.2,
      "stop_loss_percent": 0.5,
      "breakeven_trigger": 1.0,
      "volatility_alert_std": 3.0
    },
    "risk_limits": {
      "max_total_hedge": 50000,
      "daily_loss_limit": 50,
      "cooldown_hours": 12
    }
  },
  "risk": {
    "daily_loss": 0,
    "daily_loss_limit": 50,
    "cooldown_active": false,
    "cooldown_until": null,
    "max_hedge_limit": 50000
  },
  "hedge_levels": [
    {"price": 110520, "size": 250},
    {"price": 110900, "size": 150}
  ],
  "volatility": {
    "recent_data": [0.45, 0.47, 0.43],
    "last_alert": 0
  }
}
```

---

### 2. Get Positions

Get detailed information about current positions.

**Endpoint:** `GET /api/positions`

**Response (with position):**
```json
{
  "symbol": "BTC/USDT",
  "direction": "long",
  "size_contracts": 0.025,
  "size_usd": 2768.76,
  "entry_price": 110520.00,
  "current_price": 110750.50,
  "pnl": 5.76,
  "pnl_percentage": 0.21,
  "stop_loss": 110267.40,
  "breakeven_level": 111625.20,
  "leverage": 125,
  "margin_type": "cross",
  "last_trade_time": 1704361845
}
```

**Response (no position):**
```json
{
  "symbol": "BTC/USDT",
  "direction": "long",
  "size_contracts": 0,
  "size_usd": 0,
  "current_price": 110750.50,
  "message": "No active position"
}
```

---

### 3. Get Configuration

Get bot configuration settings.

**Endpoint:** `GET /api/config`

**Response:**
```json
{
  "symbol": "BTC/USDT",
  "direction": "long",
  "leverage": 125,
  "margin_type": "cross",
  "hedge_levels": [
    {"price": 110520, "size": 250},
    {"price": 110900, "size": 150}
  ],
  "timeframes": {
    "primary_entry": "15m",
    "early_entry": "5m",
    "stop_loss_primary": "30m",
    "stop_loss_early": "5m"
  },
  "thresholds": {
    "early_entry_percent": 0.2,
    "stop_loss_percent": 0.5,
    "breakeven_trigger": 1.0,
    "volatility_alert_std": 3.0
  },
  "risk_limits": {
    "max_total_hedge": 50000,
    "daily_loss_limit": 50,
    "cooldown_hours": 12
  }
}
```

---

### 4. Get Price Levels

Get hedge levels with current status and distances.

**Endpoint:** `GET /api/price-levels`

**Response:**
```json
{
  "current_price": 110750.50,
  "position_usd": 2768.76,
  "levels": [
    {
      "price": 110520,
      "size_usd": 250,
      "triggered": true,
      "distance_percentage": -0.21,
      "distance_usd": -230.50
    },
    {
      "price": 110900,
      "size_usd": 150,
      "triggered": false,
      "distance_percentage": 0.14,
      "distance_usd": 149.50
    }
  ]
}
```

---

### 5. Get Volatility

Get volatility data and metrics.

**Endpoint:** `GET /api/volatility`

**Response:**
```json
{
  "recent_values": [0.45, 0.47, 0.43, 0.46, 0.44],
  "last_alert": 1704361200,
  "alert_threshold_std": 3.0,
  "current": 0.44,
  "mean": 0.45,
  "std": 0.015
}
```

---

### 6. Health Check

Simple health check endpoint.

**Endpoint:** `GET /api/health`

**Response:**
```json
{
  "status": "ok",
  "running": true,
  "timestamp": "2025-01-04T10:30:45.123456"
}
```

---

## WebSocket Events

### Connection

**Event:** `connect`

Client connects to WebSocket server.

**Server Response:**
```json
{
  "status": "connected"
}
```

### Request Status

**Event:** `request_status`

Client requests current status.

**Server Response:** Emits `status_update` event with full status data.

### Price Updates (Server-Initiated)

**Event:** `price_update`

Server broadcasts price updates every 2 seconds.

**Data:**
```json
{
  "timestamp": "2025-01-04T10:30:45.123456",
  "price": 110750.50,
  "position_size": 0.025,
  "position_usd": 2768.76,
  "pnl": 5.76,
  "pnl_percentage": 0.21,
  "entry_price": 110520.00,
  "running": true,
  "emergency_stop": false
}
```

---

## Usage Examples

### Python

```python
import requests
import socketio

# REST API
response = requests.get('http://localhost:5000/api/status')
status = response.json()
print(f"Price: ${status['current_price']}")

# WebSocket
sio = socketio.Client()

@sio.on('connect')
def on_connect():
    print('Connected to WebSocket')
    sio.emit('request_status')

@sio.on('price_update')
def on_price_update(data):
    print(f"Price update: ${data['price']}")

sio.connect('http://localhost:5000')
sio.wait()
```

### JavaScript

```javascript
// REST API
fetch('http://localhost:5000/api/status')
  .then(response => response.json())
  .then(data => {
    console.log('Current price:', data.current_price);
    console.log('P&L:', data.position.pnl);
  });

// WebSocket
const socket = io('http://localhost:5000');

socket.on('connect', () => {
  console.log('Connected to WebSocket');
  socket.emit('request_status');
});

socket.on('price_update', (data) => {
  console.log('Price update:', data.price);
  console.log('P&L:', data.pnl);
});
```

### cURL

```bash
# Get status
curl http://localhost:5000/api/status | jq '.'

# Get positions
curl http://localhost:5000/api/positions | jq '.pnl'

# Get current price
curl http://localhost:5000/api/status | jq '.current_price'

# Get volatility
curl http://localhost:5000/api/volatility | jq '.current'

# Health check
curl http://localhost:5000/api/health
```

---

## Error Responses

### Service Unavailable (503)

Bot not initialized or error occurred.

```json
{
  "error": "Bot not initialized"
}
```

### Internal Server Error (500)

Server error occurred.

```json
{
  "error": "Error message details"
}
```

---

## Rate Limits

No rate limits currently enforced. Consider implementing for production:

- REST API: 100 requests/minute per IP
- WebSocket: 1 connection per IP, automatic reconnection allowed

---

## CORS

CORS is enabled for all origins (`*`). For production, restrict to specific domains:

```python
CORS(app, resources={r"/api/*": {"origins": "https://yourdomain.com"}})
```

---

## Security Recommendations

1. **Add Authentication**: Implement API key or JWT authentication
2. **HTTPS**: Use SSL/TLS certificates for encrypted connections
3. **Rate Limiting**: Prevent abuse with rate limiting
4. **IP Whitelisting**: Restrict access to known IPs
5. **CORS**: Restrict to specific domains in production
6. **Input Validation**: Validate all incoming data
7. **Logging**: Log all API access for monitoring

---

## Development

### Adding New Endpoints

```python
@app.route('/api/your-endpoint')
def your_endpoint():
    if bot_instance is None:
        return jsonify({"error": "Bot not initialized"}), 503

    try:
        data = {
            # Your data here
        }
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
```

### Adding WebSocket Events

```python
@socketio.on('your_event')
def handle_your_event(data):
    if bot_instance:
        try:
            # Process event
            emit('response_event', {'data': 'response'})
        except Exception as e:
            emit('error', {'message': str(e)})
```

---

## Testing

### Test with Python requests

```python
import requests

base_url = "http://localhost:5000"

# Test all endpoints
endpoints = [
    '/api/status',
    '/api/positions',
    '/api/config',
    '/api/price-levels',
    '/api/volatility',
    '/api/health'
]

for endpoint in endpoints:
    response = requests.get(f"{base_url}{endpoint}")
    print(f"{endpoint}: {response.status_code}")
    if response.status_code == 200:
        print(response.json())
```

### Test WebSocket

```python
import socketio
import time

sio = socketio.Client()

@sio.on('connect')
def on_connect():
    print('✅ Connected')

@sio.on('price_update')
def on_price(data):
    print(f"💰 Price: ${data['price']}")

sio.connect('http://localhost:5000')
time.sleep(10)
sio.disconnect()
```

---

## Monitoring

### Prometheus Metrics (Future Enhancement)

Consider adding Prometheus metrics:

```python
from prometheus_client import Counter, Gauge, Histogram

api_requests = Counter('api_requests_total', 'Total API requests')
bot_price = Gauge('bot_current_price', 'Current trading price')
bot_pnl = Gauge('bot_pnl', 'Current P&L')
```

---

## Support

For issues or questions:
- Check DASHBOARD_README.md for setup instructions
- Review bot.py for bot-specific configuration
- Check terminal output for error messages
- Test with /api/health endpoint

---

**Last Updated:** January 2025
**API Version:** 1.0.0
