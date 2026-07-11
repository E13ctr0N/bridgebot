# TOR Bridge Parser & Telegram Bot

A Python application that automatically fetches TOR obfs4 bridges from `bridges.torproject.org` and sends new bridges to a Telegram group.

**Live bot:** [@BridgeTorHelp](https://t.me/BridgeTorHelp)

## Features

- 🔍 **Automatic Bridge Parsing**: Fetches obfs4 bridges from the official TOR project website
- 📱 **Telegram Integration**: Sends new bridges to a configured Telegram group
- 💾 **Local Storage**: Tracks sent bridges using SQLite to avoid duplicates
- ⏱️ **Rate Limiting**: Respects request delays to avoid being blocked
- 🛡️ **Error Handling**: Robust error handling and logging
- 🔧 **Configurable**: Easy configuration via environment variables

## Project Structure

```
tor-bridge-bot/
├── src/
│   ├── __init__.py
│   ├── parser.py          # Bridge parsing logic
│   ├── storage.py         # SQLite storage for tracking
│   ├── telegram_bot.py    # Telegram bot functionality
│   └── main.py           # Main orchestration
├── logs/                  # Log files directory (auto-created)
├── .env                   # Environment configuration
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore rules
├── tor-bridge-bot.service # Systemd service file
├── tor-bridge-bot.timer  # Systemd timer file
├── install_linux.sh      # Linux installation script
├── setup_cron.sh         # Cron setup script
├── cleanup.sh            # Cleanup script
└── README.md             # This file
```

## Installation

1. **Clone or download the project**:
   ```bash
   git clone https://github.com/E13ctr0N/bridgebot.git
   cd bridgebot
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   - Create a local `.env` file and edit the values:
   ```env
   BOT_TOKEN=your_bot_token_here
   CHAT_ID=your_chat_id_here
   DEBUG=1
   REQUEST_DELAY=60
   ```

## Configuration

### Getting a Telegram Bot Token

1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Use `/newbot` command to create a new bot
3. Follow the instructions to get your bot token
4. Add the token to your `.env` file

### Getting a Chat ID

1. Add your bot to the target group
2. Send a message in the group
3. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. Find the `chat.id` value in the response
5. Add the chat ID to your `.env` file

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram bot token | Required |
| `CHAT_ID` | Target chat/group ID | Required |
| `DEBUG` | Enable debug logging (1/0) | 0 |
| `REQUEST_DELAY` | Delay between requests (seconds) | 60 |

## Usage

### Basic Usage

Run the bot to fetch and send new bridges:

```bash
python src/main.py
```

### Test Mode

Test your configuration without sending bridges:

```bash
python src/main.py --test
```

### Automated Execution

Set up a cron job or Windows Task Scheduler to run the bot periodically:

**Windows (Task Scheduler)**:
- Create a new task
- Set trigger to run every 1 hour
- Action: Start a program
- Program: `python`
- Arguments: `C:\path\to\bridgebot\src\main.py`

**Linux (Systemd Timer)** - Рекомендуется:
```bash
# Автоматическая установка
sudo bash install_linux.sh

# Ручная установка
sudo cp tor-bridge-bot.service /etc/systemd/system/
sudo cp tor-bridge-bot.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable tor-bridge-bot.timer
sudo systemctl start tor-bridge-bot.timer
```

**Linux (Cron)** - Альтернатива:
```bash
# Настройка cron
bash setup_cron.sh

# Или вручную
0 * * * * cd /path/to/tor-bridge-bot && python3 src/main.py
```

## How It Works

1. **Fetch**: The parser fetches the bridges page from `bridges.torproject.org`
2. **Parse**: Extracts obfs4 bridge lines from the HTML content
3. **Filter**: Checks against local SQLite database to find new bridges
4. **Send**: Sends new bridges to the configured Telegram group
5. **Store**: Marks sent bridges as processed in the database
6. **Cleanup**: Removes old bridge records (older than 30 days)

## Message Format

Bridges are sent in the following format:

```
🧅 TOR obfs4 bridges (UTC: 2025-01-04 14:30)

obfs4 1.2.3.4:443 ABCDEF1234567890ABCDEF1234567890ABCDEF12 cert=...
obfs4 5.6.7.8:443 FEDCBA0987654321FEDCBA0987654321FEDCBA09 cert=...
...
```

## Logging

Logs are written to:
- Console output (stdout)
- `logs/bridge_bot.log` file

Log levels:
- **INFO**: General operation information
- **DEBUG**: Detailed debugging information (when DEBUG=1)
- **WARNING**: Non-critical issues
- **ERROR**: Critical errors

## Security Notes

- **NEVER commit your `.env` file to version control**
- **NEVER share your BOT_TOKEN or CHAT_ID publicly**
- The bot only stores bridge hashes, not the actual bridge IPs
- Rate limiting prevents excessive requests to torproject.org
- All sensitive data is stored in environment variables
- If you accidentally expose your token, revoke it immediately at @BotFather

## Troubleshooting

### Common Issues

1. **"Missing required environment variables"**
   - Check your `.env` file exists and has correct values
   - Ensure BOT_TOKEN and CHAT_ID are set

2. **"Failed to connect to Telegram bot"**
   - Verify your BOT_TOKEN is correct
   - Check if the bot is properly created with @BotFather

3. **"No bridges found"**
   - The torproject.org website might be temporarily unavailable
   - Check your internet connection
   - Try running in test mode first

4. **"Failed to send bridges to Telegram"**
   - Verify your CHAT_ID is correct
   - Ensure the bot is added to the target group
   - Check if the bot has permission to send messages

### Debug Mode

Enable debug logging by setting `DEBUG=1` in your `.env` file. This will provide more detailed information about the parsing and sending process.

## Dependencies

- `python-telegram-bot==20.7` - Telegram Bot API wrapper
- `httpx==0.25.2` - HTTP client for fetching bridges
- `beautifulsoup4==4.12.2` - HTML parsing
- `python-dotenv==1.0.0` - Environment variable loading

## License

This project is for educational purposes. Please respect the TOR project's terms of service and use responsibly.

## Contributing

Feel free to submit issues and enhancement requests!
