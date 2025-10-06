"""
Main module for TOR bridge parser and Telegram bot.
Orchestrates the entire process with rate limiting and error handling.
"""

import asyncio
import logging
import os
import sys
from datetime import datetime
from typing import List

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from parser import TorBridgeParser
from storage import BridgeStorage
from telegram_bot import TelegramBridgeBot

# Load environment variables
load_dotenv()

# Configure logging
def setup_logging(debug: bool = False):
    """Setup logging configuration."""
    log_level = logging.DEBUG if debug else logging.INFO
    
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/bridge_bot.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Reduce noise from httpx and telegram
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('telegram').setLevel(logging.WARNING)


async def main():
    """Main function to orchestrate the bridge parsing and sending process."""
    # Load configuration
    bot_token = os.getenv('BOT_TOKEN')
    chat_id = os.getenv('CHAT_ID')
    debug = os.getenv('DEBUG', '0') == '1'
    request_delay = int(os.getenv('REQUEST_DELAY', '60'))
    
    # Setup logging
    setup_logging(debug)
    logger = logging.getLogger(__name__)
    
    # Validate configuration
    if not bot_token or not chat_id:
        logger.error("Missing required environment variables: BOT_TOKEN and CHAT_ID")
        logger.error("Please check your .env file")
        return False
    
    if bot_token == 'your_bot_token_here' or chat_id == 'your_chat_id_here':
        logger.error("Please configure your BOT_TOKEN and CHAT_ID in the .env file")
        return False
    
    logger.info("Starting TOR Bridge Bot...")
    
    try:
        # Initialize components
        parser = TorBridgeParser(request_delay=request_delay)
        storage = BridgeStorage()
        bot = TelegramBridgeBot(bot_token, chat_id)
        
        # Test bot connection
        bot_info = await bot.get_bot_info()
        if not bot_info:
            logger.error("Failed to connect to Telegram bot. Check your BOT_TOKEN")
            return False
        
        logger.info(f"Connected to bot: @{bot_info['username']}")
        
        # Get current sent bridges count
        sent_count = storage.get_sent_bridges_count()
        logger.info(f"Currently tracking {sent_count} sent bridges")
        
        # Fetch and parse bridges
        logger.info("Fetching bridges from torproject.org...")
        all_bridges = await parser.get_bridges()
        
        if not all_bridges:
            logger.warning("No bridges found. Exiting.")
            return False
        
        # Filter out already sent bridges
        new_bridges = []
        for bridge in all_bridges:
            if not storage.is_bridge_sent(bridge):
                new_bridges.append(bridge)
            else:
                logger.debug(f"Bridge already sent: {hash(bridge) % 10000}...")
        
        logger.info(f"Found {len(new_bridges)} new bridges out of {len(all_bridges)} total")
        
        if not new_bridges:
            logger.info("No new bridges to send")
            return True
        
        # Send new bridges
        logger.info("Sending new bridges to Telegram...")
        success = await bot.send_bridges(new_bridges, "obfs4")
        
        if success:
            # Mark bridges as sent
            for bridge in new_bridges:
                storage.mark_bridge_sent(bridge, "obfs4")
            
            logger.info(f"Successfully sent {len(new_bridges)} new bridges")
            
            # Cleanup old bridges (older than 30 days)
            cleaned = storage.cleanup_old_bridges(30)
            if cleaned > 0:
                logger.info(f"Cleaned up {cleaned} old bridge records")
        else:
            logger.error("Failed to send bridges to Telegram")
            return False
        
        return True
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        return True
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return False


async def test_mode():
    """Test mode to verify configuration without sending bridges."""
    print("🧪 Запуск тестового режима...")
    
    # Load configuration
    bot_token = os.getenv('BOT_TOKEN')
    chat_id = os.getenv('CHAT_ID')
    debug = os.getenv('DEBUG', '0') == '1'
    
    print(f"🔧 Токен бота: {'настроен' if bot_token and bot_token != 'your_bot_token_here' else 'не настроен'}")
    print(f"🔧 ID чата: {chat_id}")
    print(f"🔧 Режим отладки: {debug}")
    
    # Setup logging
    setup_logging(debug)
    logger = logging.getLogger(__name__)
    
    logger.info("Running in test mode...")
    print("📝 Логирование настроено")
    
    # Validate configuration
    if not bot_token or not chat_id:
        logger.error("Missing required environment variables: BOT_TOKEN and CHAT_ID")
        return False
    
    try:
        # Test bot connection
        bot = TelegramBridgeBot(bot_token, chat_id)
        bot_info = await bot.get_bot_info()
        
        if not bot_info:
            logger.error("Failed to connect to Telegram bot")
            return False
        
        logger.info(f"Bot connected: @{bot_info['username']}")
        
        # Test storage
        storage = BridgeStorage()
        sent_count = storage.get_sent_bridges_count()
        logger.info(f"Storage working: {sent_count} bridges tracked")
        
        # Test parser
        parser = TorBridgeParser()
        bridges = await parser.get_bridges()
        logger.info(f"Parser working: found {len(bridges)} bridges")
        
        # Send test message
        success = await bot.send_test_message()
        if success:
            logger.info("Test completed successfully!")
            return True
        else:
            logger.error("Test failed")
            return False
            
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        return False


if __name__ == "__main__":
    import argparse
    
    print("🚀 Запуск TOR Bridge Bot...")
    
    parser = argparse.ArgumentParser(description="TOR Bridge Bot")
    parser.add_argument("--test", action="store_true", help="Run in test mode")
    args = parser.parse_args()
    
    if args.test:
        print("🧪 Режим тестирования")
        success = asyncio.run(test_mode())
    else:
        print("🏃 Основной режим")
        success = asyncio.run(main())
    
    print(f"✅ Завершено: {'успешно' if success else 'с ошибкой'}")
    sys.exit(0 if success else 1)
