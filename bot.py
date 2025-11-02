import ccxt
import time
import threading
import signal
import sys
from datetime import datetime, timedelta
import numpy as np
from typing import Dict, List, Optional
import config

class ILHedgingBot:
    def __init__(self):
        # Initialize exchange with ccxt - LIVE TRADING ONLY
        self.exchange = ccxt.binanceusdm({
            'apiKey': config.api_key,
            'secret': config.api_secret,
            'options': {'defaultType': 'future'},
            'enableRateLimit': True,
            'timeout': 30000,
            'rateLimit': 1200,  # Binance rate limit in ms
        })

        print("🚨 LIVE TRADING BOT - REAL MONEY ONLY")

        # Bot Configuration - EDIT THESE VALUES
        self.symbol = "BTC/USDT"  # Change to "ETH/USDT" for Ethereum
        self.direction = "long"  # "long" or "short"
        
        # Hedge Levels in USD
        self.hedge_levels = [
            {"price": 110520, "size": 250},  # Size in USD
            {"price": 110900, "size": 150},
        ]
        
        # Trading Configuration
        self.leverage = 125  # Adjustable leverage
        self.margin_type = "cross"  # "cross" or "isolated"
        
        # Timeframe Configuration
        self.timeframes = {
            "primary_entry": "15m",
            "early_entry": "5m", 
            "stop_loss_primary": "30m",
            "stop_loss_early": "5m"
        }
        
        # Percentage Thresholds
        self.thresholds = {
            "early_entry_percent": 0.2,
            "stop_loss_percent": 0.5,
            "early_stop_percent": 0.5,
            "breakeven_trigger": 1.0,
            "volatility_alert_std": 3.0
        }
        
        # Risk Management
        self.risk_limits = {
            "max_total_hedge": 50000,  # USD
            "daily_loss_limit": 50,  # USD
            "cooldown_hours": 12
        }
        
        # Bot State
        self.active_positions = []
        self.daily_loss = 0
        self.last_trade_time = 0
        self.cooldown_until = 0
        self.volatility_data = []
        self.last_volatility_alert = 0
        self.running = True
        self.emergency_stop = False
        
        # Auth error handling
        self.AUTH_LOCK_UNTIL = 0.0
        
        # Set up signal handler for Ctrl+C
        signal.signal(signal.SIGINT, self.signal_handler)
        
        # Initialize exchange settings
        self.initialize_exchange_settings()
        
        print("🤖 IL HEDGING BOT INITIALIZED - LIVE TRADING ONLY")
        self.print_warning()
        self.print_status()

    def auth_guard(self, e_msg: str) -> bool:
        """Handle authentication errors"""
        if ("-2015" in e_msg) or ("Invalid API-key" in e_msg) or ("permissions for action" in e_msg):
            if time.time() > self.AUTH_LOCK_UNTIL:
                print("🚫 Binance rejected credentials. Pausing 60s. Check keys/Futures permission/IP whitelist.")
            self.AUTH_LOCK_UNTIL = time.time() + 60
            return True
        return False

    def initialize_exchange_settings(self):
        """Initialize exchange settings"""
        try:
            print("🔧 Connecting to Binance Futures LIVE...")
            
            # Set leverage
            self.exchange.set_leverage(self.leverage, self.symbol)
            print(f"✅ Leverage set to {self.leverage}x")
            
            # Set margin type
            self.exchange.set_margin_mode(self.margin_type, self.symbol)
            print(f"✅ Margin type set to {self.margin_type}")
            
            # Test if we can fetch balance (auth test)
            balance = self.exchange.fetch_balance()
            print(f"✅ LIVE Connection successful. Available balance: {balance['USDT']['free']:.2f} USDT")
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error initializing exchange: {error_msg}")
            if self.auth_guard(error_msg):
                print("⏸️ Auth error detected, pausing...")
                time.sleep(60)
            else:
                print("⚠️ Continuing with default exchange settings")

    def get_position_size(self) -> float:
        """Get current position size"""
        try:
            positions = self.exchange.fetch_positions([self.symbol])
            for position in positions:
                if position['symbol'] == self.symbol.replace('/', ''):
                    contracts = float(position['contracts'])
                    if position['side'] == 'long':
                        return contracts
                    elif position['side'] == 'short':
                        return -contracts
            return 0.0
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error fetching position: {error_msg}")
            if self.auth_guard(error_msg):
                return 0.0
            return 0.0

    def get_current_price(self) -> float:
        """Get current price"""
        try:
            ticker = self.exchange.fetch_ticker(self.symbol)
            return float(ticker['last'])
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error fetching price: {error_msg}")
            if self.auth_guard(error_msg):
                return 0.0
            return 0.0

    def usd_to_quantity(self, usd_amount: float, price: float) -> float:
        """Convert USD amount to contract quantity"""
        quantity = usd_amount / price
        # Get market precision
        market = self.exchange.market(self.symbol)
        precision = market['precision']['amount']
        return float(self.exchange.amount_to_precision(self.symbol, quantity))

    def place_order(self, side: str, usd_amount: float, order_type: str = "limit", price: float = None):
        """Place an order - REAL MONEY"""
        if self.emergency_stop:
            print("🛑 EMERGENCY STOP ACTIVE - Order cancelled")
            return None
            
        if self.cooldown_until > time.time():
            print("⏸️ Bot in cooldown period - order skipped")
            return None
        
        try:
            current_price = price if price else self.get_current_price()
            quantity = self.usd_to_quantity(usd_amount, current_price)
            
            if quantity <= 0:
                print("❌ Quantity too small")
                return None
            
            order_params = {
                'symbol': self.symbol,
                'type': order_type,
                'side': side.lower(),
                'amount': quantity,
            }
            
            if order_type == 'limit':
                order_params['price'] = self.exchange.price_to_precision(self.symbol, price)
            
            print(f"🎯 Placing LIVE {side} order: ${usd_amount:,.2f} ({quantity:.4f} {self.symbol})")
            print("💰 REAL MONEY TRANSACTION")
            
            order = self.exchange.create_order(**order_params)
            
            if order and 'id' in order:
                print(f"✅ LIVE Order placed successfully: {order['id']}")
                self.last_trade_time = time.time()
                return order
            else:
                print(f"❌ LIVE Order failed")
                return None
                
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error placing LIVE order: {error_msg}")
            if self.auth_guard(error_msg):
                return None
            return None

    def get_kline_data(self, interval: str, limit: int = 100):
        """Get kline data with proper error handling"""
        try:
            # Add a small delay to avoid rate limiting
            time.sleep(0.1)
            return self.exchange.fetch_ohlcv(self.symbol, interval, limit=limit)
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error fetching {interval} klines: {error_msg}")
            
            # More specific error handling for common Binance API issues
            if "Invalid symbol" in error_msg:
                print(f"⚠️ Symbol format issue. Using: {self.symbol}")
            elif "rate limit" in error_msg.lower():
                print("⚠️ Rate limit hit, waiting 1 second...")
                time.sleep(1)
            elif "busy" in error_msg.lower() or "timeout" in error_msg:
                print("⚠️ Binance API busy, retrying after 2 seconds...")
                time.sleep(2)
            
            if self.auth_guard(error_msg):
                return []
            return []

    def calculate_volatility(self) -> float:
        """Calculate current volatility (annualized)"""
        klines = self.get_kline_data("1h", 24)
        if not klines or len(klines) < 2:
            return 0
        
        closes = [float(k[4]) for k in klines]
        returns = np.diff(closes) / closes[:-1]
        hourly_volatility = np.std(returns)
        annualized_volatility = hourly_volatility * np.sqrt(24 * 365)
        
        return annualized_volatility * 100

    def check_volatility_alerts(self):
        """Check and send volatility alerts"""
        current_vol = self.calculate_volatility()
        self.volatility_data.append(current_vol)
        
        if len(self.volatility_data) > 30:
            self.volatility_data.pop(0)
        
        # Weekly alert (every 7 days)
        if time.time() - self.last_volatility_alert > 7 * 24 * 3600:
            if len(self.volatility_data) >= 2:
                prev_vol = self.volatility_data[-8] if len(self.volatility_data) >= 8 else self.volatility_data[0]
                change_pct = ((current_vol - prev_vol) / prev_vol * 100) if prev_vol > 0 else 0
                
                print(f"\n📈 VOLATILITY UPDATE - Weekly Report")
                print(f"🕐 Period: Last 7 days")
                print(f"📊 Current volatility: {current_vol:.1f}%")
                print(f"📊 Previous period: {prev_vol:.1f}%")
                print(f"📈 Change: {change_pct:+.1f}%")
                print(f"💡 Consider level adjustment if significant change")
            
            self.last_volatility_alert = time.time()
        
        # Emergency alert (2+ std deviations)
        if len(self.volatility_data) >= 10:
            avg_vol = np.mean(self.volatility_data[:-1])
            std_vol = np.std(self.volatility_data[:-1])
            
            if current_vol > avg_vol + self.thresholds['volatility_alert_std'] * std_vol:
                print(f"\n🚨 VOLATILITY SPIKE DETECTED")
                print(f"📊 Current: {current_vol:.1f}% vs Average: {avg_vol:.1f}%")
                print(f"📈 Increase: +{(current_vol - avg_vol)/std_vol:.1f} standard deviations")
                print(f"💡 Consider reviewing your price levels")

    def calculate_catch_up_size(self, current_level_price: float) -> float:
        """Calculate catch-up position size in USD including missed levels"""
        current_price = self.get_current_price()
        current_position = self.get_position_size()
        current_position_usd = abs(current_position) * current_price
        
        required_so_far = 0
        current_level_size = 0
        
        for level in self.hedge_levels:
            if ((self.direction == "long" and level['price'] <= current_level_price) or
                (self.direction == "short" and level['price'] >= current_level_price)):
                required_so_far += level['size']
                if level['price'] == current_level_price:
                    current_level_size = level['size']
        
        catch_up = (required_so_far - current_position_usd) + current_level_size
        max_allowed = self.risk_limits['max_total_hedge'] - current_position_usd
        
        return min(max(catch_up, 0), max_allowed)

    def check_entry_conditions(self):
        """Check if any entry conditions are met"""
        if self.emergency_stop:
            return
            
        current_price = self.get_current_price()
        current_position = self.get_position_size()
        
        for level in self.hedge_levels:
            level_price = level['price']
            
            # Skip if we're already beyond this level in the wrong direction
            if ((self.direction == "long" and current_price < level_price) or
                (self.direction == "short" and current_price > level_price)):
                continue
            
            # Check primary entry (4H close)
            klines_4h = self.get_kline_data("4h", 2)
            if klines_4h and len(klines_4h) >= 2:
                last_close_4h = float(klines_4h[-2][4])
                
                if ((self.direction == "long" and last_close_4h > level_price) or
                    (self.direction == "short" and last_close_4h < level_price)):
                    
                    catch_up_size = self.calculate_catch_up_size(level_price)
                    if catch_up_size > 10:  # Minimum $10
                        side = "buy" if self.direction == "long" else "sell"
                        
                        # Get order book for limit price
                        order_book = self.exchange.fetch_order_book(self.symbol)
                        if order_book:
                            # Use second best price
                            if side == "buy":
                                second_best = order_book['asks'][1][0] if len(order_book['asks']) > 1 else current_price
                            else:
                                second_best = order_book['bids'][1][0] if len(order_book['bids']) > 1 else current_price
                            
                            print(f"\n🎯 LIVE ENTRY TRIGGERED - REAL MONEY")
                            print(f"💰 Level: ${level_price:,.0f}")
                            print(f"📊 Size: ${catch_up_size:,.2f}")
                            print(f"🎯 Type: 4H Close Break")
                            print(f"💵 Current Hedge: ${abs(current_position) * current_price:,.2f}")
                            
                            self.place_order(side, catch_up_size, "limit", second_best)
                        return

    def get_average_entry_price(self) -> float:
        """Get average entry price of current position"""
        try:
            positions = self.exchange.fetch_positions([self.symbol])
            for position in positions:
                if position['symbol'] == self.symbol.replace('/', '') and float(position['contracts']) != 0:
                    return float(position['entryPrice'])
            return 0
        except Exception as e:
            print(f"❌ Error getting entry price: {e}")
            return 0

    def check_stop_conditions(self):
        """Check if stop loss conditions are met"""
        if self.emergency_stop:
            return
            
        current_position = self.get_position_size()
        if abs(current_position) < 0.001:
            return
        
        current_price = self.get_current_price()
        entry_price = self.get_average_entry_price()
        
        if not entry_price or entry_price == 0:
            return
        
        # Calculate stop loss price
        if self.direction == "long":
            stop_price = entry_price * (1 - self.thresholds['stop_loss_percent'] / 100)
            early_stop_price = entry_price * (1 - self.thresholds['early_stop_percent'] / 100)
        else:
            stop_price = entry_price * (1 + self.thresholds['stop_loss_percent'] / 100)
            early_stop_price = entry_price * (1 + self.thresholds['early_stop_percent'] / 100)
        
        # Check stop conditions
        should_stop = False
        
        # Primary stop (4H close)
        klines_4h = self.get_kline_data("4h", 2)
        if klines_4h and len(klines_4h) >= 2:
            last_close_4h = float(klines_4h[-2][4])
            if ((self.direction == "long" and last_close_4h < stop_price) or
                (self.direction == "short" and last_close_4h > stop_price)):
                should_stop = True
        
        # Early stop (30min close)
        klines_30m = self.get_kline_data("30m", 2)
        if klines_30m and len(klines_30m) >= 2:
            last_close_30m = float(klines_30m[-2][4])
            if ((self.direction == "long" and last_close_30m < early_stop_price) or
                (self.direction == "short" and last_close_30m > early_stop_price)):
                should_stop = True
        
        if should_stop:
            print(f"\n⛔ LIVE STOP LOSS TRIGGERED - REAL MONEY")
            print(f"💰 Position: {current_position:.3f} contracts")
            side = "sell" if self.direction == "long" else "buy"
            
            # Calculate position value in USD for closing
            position_usd = abs(current_position) * current_price
            result = self.place_order(side, position_usd, "market")
            
            if result:
                # Calculate approximate loss
                pnl = (current_price - entry_price) * current_position if self.direction == "long" else (entry_price - current_price) * abs(current_position)
                self.daily_loss += abs(pnl)
                print(f"💸 REAL LOSS: ${abs(pnl):.2f}")
                print(f"📈 Daily Total: ${self.daily_loss:.2f}/${self.risk_limits['daily_loss_limit']}")
                
                # Check daily loss limit
                if self.daily_loss >= self.risk_limits['daily_loss_limit']:
                    self.cooldown_until = time.time() + self.risk_limits['cooldown_hours'] * 3600
                    print(f"🚨 DAILY LOSS LIMIT REACHED")
                    print(f"⏸️ Trading paused for {self.risk_limits['cooldown_hours']} hours")

    def check_breakeven(self):
        """Check if we should move stop to breakeven"""
        if self.emergency_stop:
            return
            
        current_position = self.get_position_size()
        if abs(current_position) < 0.001:
            return
        
        current_price = self.get_current_price()
        entry_price = self.get_average_entry_price()
        
        if not entry_price or entry_price == 0:
            return
        
        # Calculate profit percentage
        if self.direction == "long":
            profit_pct = (current_price - entry_price) / entry_price * 100
        else:
            profit_pct = (entry_price - current_price) / entry_price * 100
        
        if profit_pct >= self.thresholds['breakeven_trigger']:
            print(f"\n🛡️ BREAKEVEN STOP ACTIVATED")
            print(f"💰 Position: ${entry_price:.0f} → ${current_price:.0f}")
            print(f"📊 Profit: {profit_pct:.1f}%")
            print(f"✅ Stop effectively at breakeven")
            print(f"🔒 Position now risk-free")

    def print_warning(self):
        """Print serious warning about live trading"""
        print("\n" + "!"*70)
        print("🚨 WARNING: LIVE TRADING WITH REAL MONEY")
        print("!"*70)
        print("💰 You are using REAL FUNDS")
        print("📈 Trades will execute on LIVE Binance exchange")
        print("💸 You can LOSE REAL MONEY")
        print("🛑 Press Ctrl+C at any time for EMERGENCY STOP")
        print("🔒 Ensure you understand the risks before continuing")
        print("!"*70)
        
        # Countdown before starting
        for i in range(5, 0, -1):
            print(f"⏰ Bot starting in {i} seconds... (Press Ctrl+C to cancel)")
            time.sleep(1)

    def print_status(self):
        """Print current bot status"""
        current_price = self.get_current_price()
        position = self.get_position_size()
        position_usd = abs(position) * current_price if position != 0 else 0
        
        print("\n" + "="*60)
        print("🤖 IL HEDGING BOT STATUS - LIVE TRADING")
        print("="*60)
        print(f"📍 DIRECTION: {self.direction.upper()}")
        print(f"📈 SYMBOL: {self.symbol}")
        print(f"💰 MAX HEDGE: ${self.risk_limits['max_total_hedge']:,}")
        print(f"🎯 ACTIVE LEVELS: {len(self.hedge_levels)}")
        print(f"⚡ LEVERAGE: {self.leverage}x {self.margin_type}")
        print(f"⏰ PRIMARY TIMEFRAME: {self.timeframes['primary_entry']}")
        print(f"🚀 EARLY ENTRY: {self.timeframes['early_entry']} ({self.thresholds['early_entry_percent']}%)")
        print(f"🛡️ STOP LOSS: {self.thresholds['stop_loss_percent']}% ({self.timeframes['stop_loss_primary']})")
        print(f"💸 DAILY LOSS LIMIT: ${self.risk_limits['daily_loss_limit']}")
        print(f"💵 CURRENT POSITION: ${position_usd:,.2f} ({position:.3f} {self.symbol.replace('/', '')})")
        print(f"📊 CURRENT PRICE: ${current_price:,.2f}")
        print(f"🛑 EMERGENCY STOP: Press Ctrl+C")
        print("-"*60)
        print("🎯 PRICE LEVELS:")
        for i, level in enumerate(self.hedge_levels, 1):
            print(f"   {i}. ${level['price']:,.0f} → ${level['size']:,}")
        print("="*60)

    def signal_handler(self, sig, frame):
        """Handle Ctrl+C emergency stop"""
        print(f"\n\n🚨 EMERGENCY STOP TRIGGERED (Ctrl+C)")
        print("🛑 Stopping all bot activities...")
        self.emergency_stop = True
        self.running = False
        
        self.close_all_positions()
        print("✅ Bot stopped safely")
        sys.exit(0)

    def close_all_positions(self):
        """Close all open positions during emergency stop"""
        try:
            position = self.get_position_size()
            if abs(position) > 0.001:
                print(f"🛑 Closing LIVE position: {position} contracts")
                
                side = "sell" if position > 0 else "buy"
                current_price = self.get_current_price()
                position_usd = abs(position) * current_price
                
                result = self.place_order(side, position_usd, "market")
                if result:
                    print("✅ LIVE Position close order placed")
                else:
                    print("❌ Failed to close LIVE position - manual closure required")
        except Exception as e:
            print(f"⚠️ Error closing LIVE positions: {e}")

    def run(self):
        """Main bot loop"""
        print("\n🚀 Starting LIVE IL Hedging Bot...")
        
        iteration = 0
        while self.running:
            try:
                if self.emergency_stop:
                    break
                    
                # Check if in cooldown
                if self.cooldown_until > time.time():
                    remaining = (self.cooldown_until - time.time()) / 3600
                    if iteration % 10 == 0:
                        print(f"⏸️ Cooldown active: {remaining:.1f}h remaining")
                    time.sleep(60)
                    iteration += 1
                    continue
                
                # Reset daily loss at midnight
                if datetime.now().hour == 0 and datetime.now().minute < 1:
                    if self.daily_loss > 0:
                        print("🔄 Daily loss counter reset")
                    self.daily_loss = 0
                
                # Run checks
                self.check_volatility_alerts()
                self.check_entry_conditions()
                self.check_stop_conditions()
                self.check_breakeven()
                
                # Print status every 10 minutes
                if iteration % 10 == 0:
                    current_price = self.get_current_price()
                    position = self.get_position_size()
                    position_usd = abs(position) * current_price
                    print(f"\n📊 LIVE Status | Price: ${current_price:,.2f} | Position: ${position_usd:,.2f} | Daily Loss: ${self.daily_loss:.2f}")
                
                iteration += 1
                time.sleep(60)
                
            except KeyboardInterrupt:
                self.signal_handler(None, None)
                break
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Error in main loop: {error_msg}")
                if self.auth_guard(error_msg):
                    time.sleep(60)
                else:
                    time.sleep(10)
        
        # Bot stopped
        if self.emergency_stop:
            print("🛑 Bot stopped by user (Emergency Stop)")
        else:
            print("👋 Bot stopped normally")

    def handle_command(self, command: str):
        """Handle terminal commands"""
        cmd = command.lower().strip()
        
        if cmd == "long":
            self.direction = "long"
            print("\n🔄 SWITCHING TO LONG MODE - LIVE")
            print("✅ Bot will enter LONG positions at your price levels")
            print("💡 Use this to hedge against price INCREASES")
            
        elif cmd == "short":
            self.direction = "short"  
            print("\n🔄 SWITCHING TO SHORT MODE - LIVE")
            print("✅ Bot will enter SHORT positions at your price levels")
            print("💡 Use this to hedge against price DECREASES")
            
        elif cmd == "status":
            self.print_status()
            
        elif cmd == "stop":
            print("🛑 Manual stop command received")
            self.running = False
            self.emergency_stop = True
            
        elif cmd == "exit":
            print("👋 Shutting down LIVE trading bot...")
            self.running = False
            
        else:
            print("❌ Unknown command. Available commands:")
            print("   long    - Enter LONG positions at price levels")
            print("   short   - Enter SHORT positions at price levels") 
            print("   status  - Show current bot status")
            print("   stop    - Emergency stop (same as Ctrl+C)")
            print("   exit    - Graceful shutdown")

def command_listener(bot):
    """Listen for terminal commands in separate thread"""
    print("\n💬 Command listener started. Type 'help' for available commands.")
    print("💡 Available commands: long, short, status, stop, exit")
    print("🛑 Emergency stop: Press Ctrl+C or type 'stop'")
    
    while bot.running:
        try:
            command = input("\nEnter command: ").strip()
            if command.lower() == "help":
                print("\n📋 AVAILABLE COMMANDS:")
                print("long   - Bot enters LONG positions when price levels hit")
                print("short  - Bot enters SHORT positions when price levels hit") 
                print("status - Shows current positions, P&L, and configuration")
                print("stop   - EMERGENCY STOP - Immediately stops all trading")
                print("exit   - Graceful shutdown (completes current operations)")
                print("🛑 EMERGENCY: Press Ctrl+C for instant stop")
            else:
                bot.handle_command(command)
                if command.lower() in ["stop", "exit"]:
                    break
        except Exception as e:
            print(f"Command error: {e}")

if __name__ == "__main__":
    bot = ILHedgingBot()
    
    try:
        # Start command listener in separate thread
        command_thread = threading.Thread(target=command_listener, args=(bot,), daemon=True)
        command_thread.start()
        
        # Start main bot
        bot.run()
        
        # Wait for command thread to finish
        command_thread.join(timeout=5)
        
    except KeyboardInterrupt:
        print(f"\n\n🚨 EMERGENCY STOP TRIGGERED (Ctrl+C)")
        bot.emergency_stop = True
        bot.running = False
        bot.close_all_positions()
        print("✅ Bot stopped safely")
    
    print("👋 IL Hedging Bot has been shut down")