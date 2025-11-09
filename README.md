# 🤖 Discord Price Tracker Bot

A Discord bot that tracks product prices from e-commerce websites (Amazon, etc.) and sends automated daily updates about price changes.

## ✨ Features

- 📊 Track up to 5 products simultaneously
- 📅 Automatic daily price checks (configurable interval)
- 🔔 Real-time notifications for price changes
- 🎯 Smart web scraping with multiple fallback strategies
- 🛡️ Error handling with screenshot debugging
- ⚙️ Easy configuration via environment variables

## 📁 Project Structure

```
discord-price-tracker/
├── bot.py                  # Main bot file with commands
├── config.py              # Configuration management
├── data.py                # JSON data persistence
├── scraper.py             # Web scraping logic
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore file
├── README.md             # This file
└── tracked_products.json # Auto-generated data file
```

## 🚀 Setup

### Prerequisites

- Python 3.8 or higher
- Google Chrome installed
- Discord Bot Token ([Create a bot](https://discord.com/developers/applications))
- Discord Channel ID ([How to get Channel ID](https://support.discord.com/hc/en-us/articles/206346498))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/discord-price-tracker.git
   cd discord-price-tracker
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   
   Copy `.env.example` to `.env` and fill in your values:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env`:
   ```env
   DISCORD_BOT_TOKEN=your_bot_token_here
   CHANNEL_ID=your_channel_id_here
   COMMAND_PREFIX=!
   MAX_TRACKED_PRODUCTS=5
   UPDATE_INTERVAL_HOURS=24
   ```

4. **Run the bot**
   ```bash
   python bot.py
   ```

## 📖 Usage

### Available Commands

| Command | Description | Usage |
|---------|-------------|-------|
| `!track <url>` | Start tracking a product | `!track https://amazon.com/product` |
| `!list` | Show all tracked products | `!list` |
| `!untrack <url>` | Stop tracking a product | `!untrack https://amazon.com/product` |
| `!hello` | Check if bot is online | `!hello` |

### Example Workflow

```bash
# Track a product
!track https://www.amazon.com/dp/B08N5WRWNW
# Response: 📦 Now tracking **Product Name** — currently €49.99 💰— 07/11/2025

# List all tracked products
!list
# Shows all products with current prices

# Remove a product
!untrack https://www.amazon.com/dp/B08N5WRWNW
# Response: 🗑️ Removed **Product Name** from your tracked list.
```

### Daily Updates

The bot automatically checks prices every 24 hours (configurable) and posts updates in your designated channel:

```
📅 Daily price check – 07/11/2025

🟢 Product Name
Old: €49.99 → New: €44.99
Price decreased by €5.00
https://amazon.com/product

✅ Daily update completed!
```

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DISCORD_BOT_TOKEN` | ✅ Yes | - | Your Discord bot token |
| `CHANNEL_ID` | ✅ Yes | - | Channel ID for daily updates |
| `COMMAND_PREFIX` | ❌ No | `!` | Bot command prefix |
| `MAX_TRACKED_PRODUCTS` | ❌ No | `5` | Max products to track |
| `UPDATE_INTERVAL_HOURS` | ❌ No | `24` | Hours between checks |

### Customization

**Change update interval:**
```env
UPDATE_INTERVAL_HOURS=12  # Check every 12 hours
```

**Change max tracked products:**
```env
MAX_TRACKED_PRODUCTS=10  # Track up to 10 products
```

**Change command prefix:**
```env
COMMAND_PREFIX=?  # Use ? instead of !
```

## 🔧 Technical Details

### Scraping Strategy

The bot uses Selenium with multiple fallback strategies:

1. **Strategy 1**: Hidden price elements (`a-offscreen`)
2. **Strategy 2**: Whole + fraction price components
3. **Strategy 3**: Pattern matching on visible elements

### Error Handling

- Automatic screenshot capture on errors
- Multiple retry strategies for price extraction
- Detailed console logging for debugging
- Graceful failure with user notifications

### Bot Architecture

```
bot.py          → Discord commands & event handlers
config.py       → Configuration & validation
data.py         → JSON file persistence
scraper.py      → Web scraping with Selenium
```

## 🛡️ Important Notes

- **Rate Limiting**: The bot includes delays to avoid being blocked
- **Headless Mode**: Browser runs in background by default
- **User Agent Rotation**: Random user agents to appear more human
- **Screenshot Debugging**: Errors are captured as screenshots

## 🐛 Troubleshooting

### Common Issues

**Bot not responding:**
- Check if `DISCORD_BOT_TOKEN` is correct
- Ensure bot has proper permissions in your server
- Verify bot is invited with message content intent

**Can't find channel:**
- Make sure `CHANNEL_ID` is a valid channel ID (not name)
- Enable Developer Mode in Discord to copy IDs
- Ensure bot has access to the channel

**Scraping fails:**
- Check if Chrome is installed
- Verify the product URL is accessible
- Look at error screenshots in project directory

**Module not found:**
```bash
pip install -r requirements.txt
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This bot is for educational purposes. Please:
- Respect websites' Terms of Service
- Follow robots.txt guidelines
- Implement appropriate rate limiting
- Use responsibly and ethically

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Support

If you encounter issues:
1. Check the troubleshooting section
2. Look at error screenshots in the project directory
3. Open an issue on GitHub with error details

---

Made with ❤️ for tracking those sweet deals!