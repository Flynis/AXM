# 🚀 Quick Start Guide

Get your Trading Bot Status Dashboard running in 5 minutes!

## ⚡ Fast Track

```bash
# 1. Run setup script
./setup.sh

# 2. Configure API keys
cp config.py.template config.py
# Edit config.py with your Binance API credentials

# 3. Start bot with dashboard
python bot_with_dashboard.py

# 4. Open dashboard
# Navigate to: http://localhost:5000
```

---

## 📋 Prerequisites

- Python 3.8 or higher
- Binance account with Futures enabled
- Binance API key with Futures trading permission

---

## 🔧 Installation

### Option 1: Automated Setup (Recommended)

```bash
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Create config file
cp config.py.template config.py

# Edit config.py with your credentials
nano config.py  # or your preferred editor
```

---

## 🔑 API Configuration

1. Log in to Binance
2. Go to **Profile > API Management**
3. Create new API key
4. Enable **Futures** permission
5. Add IP whitelist (recommended)
6. Copy credentials to `config.py`:

```python
api_key = "your_actual_api_key"
api_secret = "your_actual_secret"
```

---

## 🏃 Running the Bot

### Standard Mode (with Dashboard)

```bash
python bot_with_dashboard.py
```

### Original CLI Mode

```bash
python bot.py
```

---

## 🌐 Accessing the Dashboard

### Local Access
```
http://localhost:5000
```

### Network Access
```
http://YOUR_IP_ADDRESS:5000
```

Find your IP:
- **Mac/Linux**: `ifconfig | grep inet`
- **Windows**: `ipconfig`

---

## 📊 What You'll See

### Dashboard Features:
- ✅ Real-time price updates (every 2 seconds)
- ✅ Current position and P&L
- ✅ Risk management metrics
- ✅ Hedge level tracking
- ✅ Price & P&L charts
- ✅ Volatility monitoring
- ✅ Bot configuration display

---

## 🎮 Available Commands

While bot is running, type these commands in terminal:

| Command | Action |
|---------|--------|
| `long` | Switch to long positions |
| `short` | Switch to short positions |
| `status` | Print status to terminal |
| `stop` | Emergency stop all trading |
| `exit` | Graceful shutdown |
| `help` | Show available commands |

---

## 🔍 Verify Installation

### 1. Check if server is running
```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{"status": "ok", "running": true, "timestamp": "..."}
```

### 2. Check bot status
```bash
curl http://localhost:5000/api/status
```

### 3. Open dashboard in browser
Navigate to `http://localhost:5000`

---

## 🐛 Common Issues

### "Port already in use"
```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>
```

### "Module not found"
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### "Bot not initialized"
- Check `config.py` exists and has valid credentials
- Verify Binance API key has Futures permissions
- Check API key IP whitelist settings

### Dashboard won't load
- Clear browser cache (Ctrl+F5)
- Check terminal for error messages
- Verify Flask is running: `http://localhost:5000/api/health`

---

## ⚙️ Configuration

### Bot Settings (bot.py)

Quick configurations you might want to change:

```python
# Line 26-27: Trading pair and direction
self.symbol = "BTC/USDT"  # Change to ETH/USDT, etc.
self.direction = "long"   # or "short"

# Line 30-33: Hedge levels (edit these!)
self.hedge_levels = [
    {"price": 110520, "size": 250},  # Your price levels
    {"price": 110900, "size": 150},
]

# Line 36-37: Leverage and margin
self.leverage = 125
self.margin_type = "cross"  # or "isolated"
```

### Server Settings (bot_with_dashboard.py)

```python
# Line 31: Change host/port if needed
api_server.start_server(bot, host='0.0.0.0', port=5000)
```

---

## 📱 Mobile Access

1. Find your computer's IP address
2. Ensure both devices are on same network
3. Open on mobile: `http://YOUR_IP:5000`
4. Add to home screen for app-like experience

---

## 🔒 Security Checklist

- [ ] Never commit `config.py` to git
- [ ] Use IP whitelist on Binance API
- [ ] Enable only necessary API permissions
- [ ] Disable withdrawal permission on API key
- [ ] Use strong, unique API keys
- [ ] Monitor dashboard regularly
- [ ] Start with small test amounts

---

## 📚 Documentation

- **Full Guide**: [DASHBOARD_README.md](DASHBOARD_README.md)
- **API Reference**: [API_REFERENCE.md](API_REFERENCE.md)
- **Bot Configuration**: See bot.py comments

---

## 🆘 Help

### Get Health Status
```bash
curl http://localhost:5000/api/health
```

### View Bot Logs
Check terminal output where bot is running

### Stop Bot Immediately
Press `Ctrl+C` or type `stop` command

---

## ✅ Success Checklist

After starting, verify:

- [ ] Terminal shows "BOT AND DASHBOARD STARTED SUCCESSFULLY"
- [ ] Dashboard URL is displayed
- [ ] Browser loads dashboard at http://localhost:5000
- [ ] Connection indicator shows "Connected" (green dot)
- [ ] Current price is displaying
- [ ] Bot status shows "Running"
- [ ] No error messages in terminal

---

## 🎯 Next Steps

1. ✅ Monitor the dashboard
2. ✅ Check position tracking
3. ✅ Review risk management settings
4. ✅ Test with small amounts first
5. ✅ Set up alerts (future enhancement)

---

## 💡 Pro Tips

1. **Keep Dashboard Open**: Monitor in a dedicated browser tab or screen
2. **Watch Risk Limits**: The progress bar turns red when approaching limits
3. **Check Volatility**: High volatility may require strategy adjustments
4. **Use Multiple Monitors**: Terminal on one screen, dashboard on another
5. **Set Price Alerts**: Monitor hedge level distances
6. **Regular Checks**: Review P&L and position size regularly

---

## 🚨 Important Warnings

- **LIVE TRADING**: This bot trades with real money
- **No Guarantees**: Trading carries risk of loss
- **Monitor Actively**: Don't leave bot unattended
- **Test First**: Always start with small amounts
- **Emergency Stop**: Keep the stop command ready

---

## 📞 Support Resources

- **Setup Issues**: See DASHBOARD_README.md
- **API Questions**: See API_REFERENCE.md
- **Bot Configuration**: Check bot.py comments
- **Error Messages**: Review terminal output

---

## 🎉 You're Ready!

Your trading bot dashboard is now set up and ready to use. Start small, monitor actively, and trade responsibly!

**Happy Trading! 🚀📊💰**

---

*Last Updated: January 2025*
