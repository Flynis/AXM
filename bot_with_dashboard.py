"""
Enhanced Trading Bot with Integrated Status Dashboard
Run this file to start the bot with the web dashboard
"""

import threading
import time
from bot import ILHedgingBot
import api_server

def start_bot_with_dashboard():
    """
    Start the trading bot with integrated web dashboard
    """
    print("=" * 60)
    print("🚀 STARTING IL HEDGING BOT WITH STATUS DASHBOARD")
    print("=" * 60)

    # Initialize the bot
    print("\n📊 Initializing bot...")
    bot = ILHedgingBot()

    # Start API server in a separate thread
    print("\n🌐 Starting web dashboard...")
    api_thread = threading.Thread(
        target=api_server.start_server,
        args=(bot, '0.0.0.0', 5000),
        daemon=True
    )
    api_thread.start()

    # Give the API server time to start
    time.sleep(2)

    print("\n" + "=" * 60)
    print("✅ BOT AND DASHBOARD STARTED SUCCESSFULLY!")
    print("=" * 60)
    print("\n📊 Dashboard URL: http://localhost:5000")
    print("🌐 External URL: http://0.0.0.0:5000")
    print("\n📡 API Endpoints:")
    print("   - Status:       http://localhost:5000/api/status")
    print("   - Positions:    http://localhost:5000/api/positions")
    print("   - Config:       http://localhost:5000/api/config")
    print("   - Price Levels: http://localhost:5000/api/price-levels")
    print("   - Volatility:   http://localhost:5000/api/volatility")
    print("   - Health:       http://localhost:5000/api/health")
    print("\n💡 WebSocket enabled for real-time updates")
    print("\n" + "=" * 60)
    print("⚠️  LIVE TRADING ACTIVE - USE WITH CAUTION")
    print("=" * 60)

    # Start command listener in a separate thread
    command_thread = threading.Thread(target=command_listener, args=(bot,), daemon=True)
    command_thread.start()

    # Run the main bot loop
    try:
        bot.run()
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down bot and dashboard...")
        bot.running = False
        print("✅ Shutdown complete")

def command_listener(bot):
    """
    Listen for user commands
    """
    print("\n💬 Command listener ready (type 'help' for commands)")
    print("-" * 60)

    while bot.running:
        try:
            command = input("\n> ").strip().lower()

            if command:
                result = bot.handle_command(command)
                if result == "exit":
                    break

        except EOFError:
            break
        except Exception as e:
            print(f"❌ Error processing command: {e}")

if __name__ == "__main__":
    start_bot_with_dashboard()
