# 🤖 Trading Bot Status Dashboard

A comprehensive real-time status dashboard for the IL Hedging Trading Bot with WebSocket support, live price updates, position tracking, and risk management monitoring.

## ✨ Features

### 📊 Real-Time Monitoring
- **Live Price Updates**: WebSocket-powered real-time price streaming (updates every 2 seconds)
- **Position Tracking**: Monitor open positions, P&L, and entry prices in real-time
- **Risk Management**: Track daily losses, cooldown status, and risk limits
- **Hedge Levels**: Visual display of all configured hedge levels with trigger status

### 📈 Visualizations
- **Price & P&L Chart**: Historical price and profit/loss tracking with dual-axis charts
- **Volatility Chart**: Real-time volatility monitoring and trend analysis
- **Progress Bars**: Visual risk limit tracking with color-coded warnings

### 🎨 Modern UI
- **Dark Theme**: Eye-friendly dark interface optimized for extended monitoring
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Live Status Indicators**: Connection status, bot status, and emergency alerts
- **Color-Coded Metrics**: Instant visual feedback for profits, losses, and alerts

### 🔌 API Endpoints
- `GET /api/status` - Comprehensive bot status
- `GET /api/positions` - Detailed position information
- `GET /api/config` - Bot configuration
- `GET /api/price-levels` - Hedge levels with distances
- `GET /api/volatility` - Volatility metrics and history
- `GET /api/health` - Health check endpoint
- `WebSocket /` - Real-time price and status updates

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Bot

Create `config.py` with your Binance API credentials:

```python
# config.py
api_key = "your_binance_api_key"
api_secret = "your_binance_api_secret"
```

### 3. Start Bot with Dashboard

```bash
python bot_with_dashboard.py
```

### 4. Access Dashboard

Open your browser and navigate to:
- **Local**: http://localhost:5000
- **Network**: http://0.0.0.0:5000

## 📁 File Structure

```
AXM/
├── bot.py                          # Main trading bot
├── bot_with_dashboard.py           # Integrated launcher
├── api_server.py                   # Flask API server
├── config.py                       # API credentials (create this)
├── requirements.txt                # Python dependencies
├── DASHBOARD_README.md            # This file
└── dashboard/
    ├── templates/
    │   └── dashboard.html          # Main dashboard page
    └── static/
        ├── css/
        │   └── dashboard.css       # Styling
        └── js/
            └── dashboard.js        # Real-time updates & charts
```

## 🎯 Dashboard Components

### 1. Bot Status Card
- Bot running status (Running/Stopped)
- Trading symbol (e.g., BTC/USDT)
- Direction (Long/Short)
- Leverage and margin type
- Last update timestamp

### 2. Current Price Card
- Large, prominent price display
- Price change indicator with color coding
- Real-time WebSocket updates

### 3. Active Position Card
- Position size (contracts and USD)
- Entry price
- Unrealized P&L
- P&L percentage
- Color-coded profit/loss

### 4. Risk Management Card
- Daily loss tracking
- Visual progress bar (turns red when approaching limits)
- Cooldown status
- Maximum hedge limit display

### 5. Hedge Levels Card
- All configured price levels
- Size per level
- Triggered status (✅ or distance away)
- Distance in USD and percentage

### 6. Price & P&L Chart
- Historical price data
- P&L over time
- Dual-axis for price and profit
- Smooth line animations

### 7. Volatility Card
- Current volatility
- Mean and standard deviation
- Historical volatility chart
- Alert threshold monitoring

### 8. Configuration Card
- All timeframe settings
- Threshold percentages
- Risk management parameters

## 🔧 Configuration

### Bot Settings (in `bot.py`)

```python
# Trading Configuration
self.symbol = "BTC/USDT"
self.direction = "long"  # or "short"
self.leverage = 125
self.margin_type = "cross"  # or "isolated"

# Hedge Levels
self.hedge_levels = [
    {"price": 110520, "size": 250},  # Price and size in USD
    {"price": 110900, "size": 150},
]

# Timeframes
self.timeframes = {
    "primary_entry": "15m",
    "early_entry": "5m",
    "stop_loss_primary": "30m",
    "stop_loss_early": "5m"
}

# Thresholds
self.thresholds = {
    "early_entry_percent": 0.2,
    "stop_loss_percent": 0.5,
    "breakeven_trigger": 1.0,
    "volatility_alert_std": 3.0
}

# Risk Limits
self.risk_limits = {
    "max_total_hedge": 50000,  # USD
    "daily_loss_limit": 50,     # USD
    "cooldown_hours": 12
}
```

### Server Settings (in `bot_with_dashboard.py`)

```python
# Change host and port if needed
api_server.start_server(bot, host='0.0.0.0', port=5000)
```

## 🌐 Network Access

### Local Access
- URL: `http://localhost:5000`
- Only accessible from the same computer

### Network Access
- URL: `http://YOUR_IP:5000`
- Accessible from any device on the same network
- To find your IP:
  - **Windows**: `ipconfig`
  - **Mac/Linux**: `ifconfig` or `ip addr`

### Remote Access
To access from outside your network:
1. Set up port forwarding on your router (port 5000)
2. Use your public IP address
3. Consider using a reverse proxy (nginx) with SSL for security

## 🔐 Security Recommendations

1. **API Credentials**: Never commit `config.py` to version control
2. **Network Security**: Use a firewall to restrict dashboard access
3. **SSL/TLS**: For production, use HTTPS with proper certificates
4. **Authentication**: Consider adding basic auth for the dashboard
5. **IP Whitelisting**: Restrict Binance API key to specific IPs

## 📊 API Usage Examples

### Python
```python
import requests

# Get bot status
response = requests.get('http://localhost:5000/api/status')
status = response.json()
print(f"Current price: ${status['current_price']}")
```

### cURL
```bash
# Get positions
curl http://localhost:5000/api/positions

# Get volatility
curl http://localhost:5000/api/volatility

# Health check
curl http://localhost:5000/api/health
```

### JavaScript
```javascript
// Fetch status
fetch('http://localhost:5000/api/status')
    .then(response => response.json())
    .then(data => console.log('Bot status:', data));

// WebSocket connection
const socket = io('http://localhost:5000');
socket.on('price_update', (data) => {
    console.log('Price update:', data.price);
});
```

## 🐛 Troubleshooting

### Dashboard not loading
1. Check if server is running: `http://localhost:5000/api/health`
2. Verify port 5000 is not in use: `lsof -i :5000` (Mac/Linux) or `netstat -ano | findstr :5000` (Windows)
3. Check firewall settings

### WebSocket not connecting
1. Ensure `flask-socketio` is installed: `pip install flask-socketio`
2. Check browser console for errors (F12)
3. Verify WebSocket port is not blocked

### API returns 503 error
- Bot not initialized properly
- Check `config.py` exists with valid credentials
- Verify Binance API keys have Futures trading permissions

### Charts not updating
1. Check browser console for JavaScript errors
2. Verify Chart.js is loading (check network tab)
3. Clear browser cache and reload

## 🚀 Enhancements & Improvements

### Current Enhancements
1. **WebSocket Integration**: Real-time updates without polling
2. **Dual Charts**: Price and volatility visualization
3. **Progress Tracking**: Visual risk limit monitoring
4. **Responsive Design**: Works on all device sizes
5. **Color Coding**: Instant visual feedback for all metrics
6. **Live Indicators**: Connection status and bot health
7. **Emergency Alerts**: Prominent warning for emergency stops

### Future Enhancement Ideas
1. **Historical Data**: Store and display trade history
2. **Push Notifications**: Alerts for significant events
3. **Multi-Bot Support**: Monitor multiple bot instances
4. **Strategy Backtesting**: Visual backtesting interface
5. **Advanced Analytics**: More detailed performance metrics
6. **Mobile App**: Native iOS/Android companion app
7. **Authentication**: User login and role-based access
8. **Alert System**: Email/SMS/Telegram notifications
9. **Export Data**: CSV/JSON export for analysis
10. **Custom Indicators**: Add custom technical indicators

### Performance Optimizations
- **Data Compression**: Gzip compression for API responses
- **Caching**: Redis cache for frequently accessed data
- **Database**: PostgreSQL for persistent storage
- **Load Balancing**: Support for multiple dashboard instances
- **CDN**: Static asset delivery via CDN

## 📝 Commands (via Terminal)

While the bot is running with the dashboard, you can still use terminal commands:

- `long` - Switch to long positions
- `short` - Switch to short positions
- `status` - Print status to terminal
- `stop` - Emergency stop
- `exit` - Graceful shutdown
- `help` - Show available commands

## 🔍 Monitoring Tips

1. **Keep Dashboard Open**: Monitor in a browser tab or dedicated screen
2. **Check Risk Limits**: Watch the daily loss progress bar
3. **Monitor Hedge Levels**: Track which levels have triggered
4. **Watch Volatility**: High volatility may require strategy adjustments
5. **Emergency Stop**: Dashboard shows prominent warning if activated

## 📞 Support

- **Documentation**: See this README
- **Issues**: Check bot.py for error messages
- **Logs**: Terminal output shows all bot activity
- **Health Check**: `http://localhost:5000/api/health`

## ⚠️ Important Notes

- **LIVE TRADING**: This bot trades with real money on Binance Futures
- **Risk Warning**: Futures trading carries significant risk
- **Test First**: Always test with small amounts first
- **Monitor Regularly**: Keep the dashboard open during trading
- **Emergency Stop**: Use the stop command immediately if needed

## 📄 License

See main project license.

## 🎉 Conclusion

You now have a fully functional, real-time status dashboard for your trading bot with:
- ✅ Live WebSocket updates
- ✅ Beautiful, responsive UI
- ✅ Comprehensive monitoring
- ✅ Risk management tracking
- ✅ Visual charts and analytics
- ✅ RESTful API endpoints

Happy trading! 🚀📊
