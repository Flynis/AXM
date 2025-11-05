"""
Flask API Server for Trading Bot Status Dashboard
Provides REST endpoints and WebSocket for real-time bot monitoring
"""

from flask import Flask, jsonify, render_template, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import threading
import time
import json
from datetime import datetime
import os

app = Flask(__name__, static_folder='dashboard/static', template_folder='dashboard/templates')
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global bot instance reference
bot_instance = None

def set_bot_instance(bot):
    """Set the bot instance to be monitored"""
    global bot_instance
    bot_instance = bot

@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get comprehensive bot status"""
    if bot_instance is None:
        return jsonify({"error": "Bot not initialized"}), 503

    try:
        current_price = bot_instance.get_current_price()
        position_size = bot_instance.get_position_size()
        position_usd = abs(position_size * current_price)

        # Get entry price if position exists
        entry_price = None
        pnl = None
        pnl_percentage = None

        if abs(position_size) > 0:
            entry_price = bot_instance.get_average_entry_price()
            if entry_price:
                pnl = (current_price - entry_price) * position_size
                pnl_percentage = ((current_price - entry_price) / entry_price) * 100

        status = {
            "timestamp": datetime.now().isoformat(),
            "running": bot_instance.running,
            "emergency_stop": bot_instance.emergency_stop,
            "symbol": bot_instance.symbol,
            "direction": bot_instance.direction,
            "current_price": current_price,
            "position": {
                "size_contracts": position_size,
                "size_usd": position_usd,
                "entry_price": entry_price,
                "pnl": pnl,
                "pnl_percentage": pnl_percentage
            },
            "configuration": {
                "leverage": bot_instance.leverage,
                "margin_type": bot_instance.margin_type,
                "timeframes": bot_instance.timeframes,
                "thresholds": bot_instance.thresholds,
                "risk_limits": bot_instance.risk_limits
            },
            "risk": {
                "daily_loss": bot_instance.daily_loss,
                "daily_loss_limit": bot_instance.risk_limits["daily_loss_limit"],
                "cooldown_active": bot_instance.cooldown_until > time.time(),
                "cooldown_until": bot_instance.cooldown_until if bot_instance.cooldown_until > time.time() else None,
                "max_hedge_limit": bot_instance.risk_limits["max_total_hedge"]
            },
            "hedge_levels": bot_instance.hedge_levels,
            "volatility": {
                "recent_data": bot_instance.volatility_data[-10:] if bot_instance.volatility_data else [],
                "last_alert": bot_instance.last_volatility_alert
            }
        }

        return jsonify(status)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/positions')
def get_positions():
    """Get detailed position information"""
    if bot_instance is None:
        return jsonify({"error": "Bot not initialized"}), 503

    try:
        current_price = bot_instance.get_current_price()
        position_size = bot_instance.get_position_size()

        if abs(position_size) > 0:
            entry_price = bot_instance.get_average_entry_price()
            position_usd = abs(position_size * current_price)
            pnl = (current_price - entry_price) * position_size
            pnl_percentage = ((current_price - entry_price) / entry_price) * 100

            # Calculate stop loss and breakeven levels
            if bot_instance.direction == "long":
                stop_loss = entry_price * (1 - bot_instance.thresholds["stop_loss_percent"] / 100)
                breakeven = entry_price * (1 + bot_instance.thresholds["breakeven_trigger"] / 100)
            else:
                stop_loss = entry_price * (1 + bot_instance.thresholds["stop_loss_percent"] / 100)
                breakeven = entry_price * (1 - bot_instance.thresholds["breakeven_trigger"] / 100)

            position_data = {
                "symbol": bot_instance.symbol,
                "direction": bot_instance.direction,
                "size_contracts": position_size,
                "size_usd": position_usd,
                "entry_price": entry_price,
                "current_price": current_price,
                "pnl": pnl,
                "pnl_percentage": pnl_percentage,
                "stop_loss": stop_loss,
                "breakeven_level": breakeven,
                "leverage": bot_instance.leverage,
                "margin_type": bot_instance.margin_type,
                "last_trade_time": bot_instance.last_trade_time
            }
        else:
            position_data = {
                "symbol": bot_instance.symbol,
                "direction": bot_instance.direction,
                "size_contracts": 0,
                "size_usd": 0,
                "current_price": current_price,
                "message": "No active position"
            }

        return jsonify(position_data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/config')
def get_config():
    """Get bot configuration"""
    if bot_instance is None:
        return jsonify({"error": "Bot not initialized"}), 503

    config = {
        "symbol": bot_instance.symbol,
        "direction": bot_instance.direction,
        "leverage": bot_instance.leverage,
        "margin_type": bot_instance.margin_type,
        "hedge_levels": bot_instance.hedge_levels,
        "timeframes": bot_instance.timeframes,
        "thresholds": bot_instance.thresholds,
        "risk_limits": bot_instance.risk_limits
    }

    return jsonify(config)

@app.route('/api/price-levels')
def get_price_levels():
    """Get hedge levels with status"""
    if bot_instance is None:
        return jsonify({"error": "Bot not initialized"}), 503

    try:
        current_price = bot_instance.get_current_price()
        position_size = bot_instance.get_position_size()
        position_usd = abs(position_size * current_price)

        levels = []
        for level in bot_instance.hedge_levels:
            level_price = level['price']
            level_size = level['size']

            # Determine if level has been triggered
            if bot_instance.direction == "long":
                triggered = current_price >= level_price
            else:
                triggered = current_price <= level_price

            # Calculate distance from current price
            distance_pct = ((level_price - current_price) / current_price) * 100

            levels.append({
                "price": level_price,
                "size_usd": level_size,
                "triggered": triggered,
                "distance_percentage": distance_pct,
                "distance_usd": level_price - current_price
            })

        return jsonify({
            "current_price": current_price,
            "position_usd": position_usd,
            "levels": levels
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/volatility')
def get_volatility():
    """Get volatility data and metrics"""
    if bot_instance is None:
        return jsonify({"error": "Bot not initialized"}), 503

    volatility_data = {
        "recent_values": bot_instance.volatility_data[-30:] if bot_instance.volatility_data else [],
        "last_alert": bot_instance.last_volatility_alert,
        "alert_threshold_std": bot_instance.thresholds["volatility_alert_std"]
    }

    if bot_instance.volatility_data:
        import numpy as np
        volatility_data["current"] = bot_instance.volatility_data[-1] if bot_instance.volatility_data else None
        volatility_data["mean"] = float(np.mean(bot_instance.volatility_data))
        volatility_data["std"] = float(np.std(bot_instance.volatility_data))

    return jsonify(volatility_data)

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    if bot_instance is None:
        return jsonify({"status": "error", "message": "Bot not initialized"}), 503

    return jsonify({
        "status": "ok",
        "running": bot_instance.running,
        "timestamp": datetime.now().isoformat()
    })

# WebSocket Events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f"Client connected: {request.sid if 'request' in dir() else 'unknown'}")
    emit('connection_response', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f"Client disconnected")

@socketio.on('request_status')
def handle_status_request():
    """Handle status request from client"""
    if bot_instance:
        try:
            status_data = get_status().get_json()
            emit('status_update', status_data)
        except Exception as e:
            emit('error', {'message': str(e)})

def broadcast_status():
    """Broadcast status to all connected clients"""
    while True:
        if bot_instance:
            try:
                # Get current status
                current_price = bot_instance.get_current_price()
                position_size = bot_instance.get_position_size()
                position_usd = abs(position_size * current_price)

                # Calculate PnL if position exists
                pnl = None
                pnl_percentage = None
                entry_price = None

                if abs(position_size) > 0:
                    entry_price = bot_instance.get_average_entry_price()
                    if entry_price:
                        pnl = (current_price - entry_price) * position_size
                        pnl_percentage = ((current_price - entry_price) / entry_price) * 100

                # Broadcast update
                socketio.emit('price_update', {
                    'timestamp': datetime.now().isoformat(),
                    'price': current_price,
                    'position_size': position_size,
                    'position_usd': position_usd,
                    'pnl': pnl,
                    'pnl_percentage': pnl_percentage,
                    'entry_price': entry_price,
                    'running': bot_instance.running,
                    'emergency_stop': bot_instance.emergency_stop
                })

            except Exception as e:
                print(f"Error broadcasting status: {e}")

        time.sleep(2)  # Update every 2 seconds

def start_server(bot, host='0.0.0.0', port=5000):
    """Start the Flask API server"""
    set_bot_instance(bot)

    # Start broadcast thread
    broadcast_thread = threading.Thread(target=broadcast_status, daemon=True)
    broadcast_thread.start()

    print(f"🌐 Starting API server on http://{host}:{port}")
    print(f"📊 Dashboard available at http://{host}:{port}/")
    print(f"🔌 WebSocket enabled for real-time updates")

    # Run server
    socketio.run(app, host=host, port=port, debug=False, allow_unsafe_werkzeug=True)

if __name__ == "__main__":
    print("⚠️  This module should be imported and started with start_server(bot_instance)")
    print("Example: api_server.start_server(bot, host='0.0.0.0', port=5000)")
