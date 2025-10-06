"""
Telegram bot module for sending TOR bridges to a group.
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Optional
from telegram import Bot
from telegram.error import TelegramError

logger = logging.getLogger(__name__)


class TelegramBridgeBot:
    """Telegram bot for sending TOR bridges to a group."""
    
    def __init__(self, bot_token: str, chat_id: str):
        """Initialize the bot with token and chat ID."""
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.bot = Bot(token=bot_token)
        self.max_message_length = 4096  # Telegram's limit
    
    async def send_bridges(self, bridges: List[str], bridge_type: str = "obfs4") -> bool:
        """Send bridges to the Telegram group."""
        if not bridges:
            logger.warning("No bridges to send")
            return False
        
        try:
            # Format the message
            message = self._format_bridge_message(bridges, bridge_type)
            
            # Send the message
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
            
            logger.info(f"Successfully sent {len(bridges)} bridges to chat {self.chat_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error while sending bridges: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error while sending bridges: {e}")
            return False
    
    def _format_bridge_message(self, bridges: List[str], bridge_type: str) -> str:
        """Format bridges into a Telegram message."""
        # Header with emoji and timestamp
        utc_time = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
        header = f"🌍 TOR {bridge_type} bridges (UTC: {utc_time})\n\n"
        
        # Format bridges with monospace font and better spacing
        bridge_lines = []
        for bridge in bridges:
            # Add monospace formatting and extra spacing for readability
            formatted_bridge = f"<code>{bridge}</code>"
            bridge_lines.append(formatted_bridge)
        
        # Join with double newlines for better readability
        bridge_text = "\n\n".join(bridge_lines)
        
        # Combine header and bridges
        message = header + bridge_text
        
        # Check message length and truncate if necessary
        if len(message) > self.max_message_length:
            # Calculate how many bridges we can fit
            available_length = self.max_message_length - len(header) - 50  # 50 chars buffer
            truncated_bridges = []
            
            for bridge in bridges:
                test_bridge = f"<code>{bridge}</code>"
                test_message = header + "\n\n".join(truncated_bridges + [test_bridge])
                
                if len(test_message) <= self.max_message_length:
                    truncated_bridges.append(test_bridge)
                else:
                    break
            
            bridge_text = "\n\n".join(truncated_bridges)
            message = header + bridge_text
            
            if len(bridges) > len(truncated_bridges):
                remaining = len(bridges) - len(truncated_bridges)
                message += f"\n\n... and {remaining} more bridges"
        
        return message
    
    async def send_test_message(self) -> bool:
        """Send a test message to verify bot configuration."""
        try:
            test_message = "🌍 TOR Bridge Bot is running!\n\n<code>Test message sent successfully.</code>"
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=test_message,
                parse_mode='HTML'
            )
            logger.info("Test message sent successfully")
            return True
        except TelegramError as e:
            logger.error(f"Failed to send test message: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending test message: {e}")
            return False
    
    async def get_bot_info(self) -> Optional[dict]:
        """Get bot information to verify token."""
        try:
            bot_info = await self.bot.get_me()
            logger.info(f"Bot info: @{bot_info.username} ({bot_info.first_name})")
            return {
                'id': bot_info.id,
                'username': bot_info.username,
                'first_name': bot_info.first_name
            }
        except TelegramError as e:
            logger.error(f"Failed to get bot info: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting bot info: {e}")
            return None
