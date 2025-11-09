import discord
from discord.ext import commands
import asyncio
from datetime import datetime

from config import Config
from data import Data
from scraper import Scraper


# Initialize bot
intents = discord.Intents.default()
intents.message_content = True 
bot = commands.Bot(command_prefix=Config.COMMAND_PREFIX, intents=intents)

# Initialize data handler
data = Data()


@bot.event
async def on_ready():
    """Event handler for when the bot is ready."""
    print(f"✅ Logged in as {bot.user}")
    bot.loop.create_task(daily_price_update())


@bot.command()
async def hello(ctx):
    """Check if the bot is alive."""
    await ctx.send(f"Hey {ctx.author.name}! I'm alive and ready.")


@bot.command()
async def track(ctx, url: str):
    """
    Track a product URL for price changes.
    
    Usage: !track <url>
    """
    tracked_products = data.load_tracked_products()
 
    if len(tracked_products) > Config.MAX_TRACKED_PRODUCTS:
        await ctx.send(f"❌ You can only track up to {Config.MAX_TRACKED_PRODUCTS} products at once.")
        return
    
    if url in tracked_products:
        await ctx.send("⚠️ This URL is already being tracked.")
        return 
    
    scraper = Scraper()
    tracked_products[url] = scraper.get_data(url)
    data.save_tracked_products(tracked_products)
    await ctx.send(f"📦 Now tracking **{tracked_products[url]['product_name']}** — currently {tracked_products[url]['currency']}{tracked_products[url]['price']} 💰— {tracked_products[url]['date']}")


@bot.command()
async def list(ctx):
    """List all tracked products."""
    tracked_products = data.load_tracked_products()

    if not tracked_products:
        await ctx.send("📭 No products are being tracked right now.")
        return

    msg = "**📦 Currently tracked products:**\n"

    for i, (url, d) in enumerate(tracked_products.items(), 1):
        line = f"{i}. **{d['product_name']}** – {d['currency']}{d['price']} (as of {d['date']})\n{url}\n\n"

        # Split messages if too long
        if len(msg) + len(line) > 2000:
            await ctx.send(msg)
            msg = ""

        msg += line

    if msg:
        await ctx.send(msg)


@bot.command()
async def untrack(ctx, url: str):
    """
    Stop tracking a product URL.
    
    Usage: !untrack <url>
    """
    tracked_products = data.load_tracked_products()

    if not tracked_products:
        await ctx.send("📭 There are no products to untrack right now.")
        return

    # Clean only angle brackets (Discord formatting)
    url = url.strip("<>")


    if url in tracked_products:
        product_name = tracked_products[url]["product_name"]
        del tracked_products[url]

        data.save_tracked_products(tracked_products)

        await ctx.send(f"🗑️ Removed **{product_name}** from your tracked list.")
    else:
        await ctx.send("⚠️ Invalid URL — this item is not being tracked.")


async def daily_price_update():
    """Run every 24h and post price updates in a channel."""
    await bot.wait_until_ready()
    
    # Use correct env variable name and convert to int
    channel_id = int(Config.CHANNEL_ID)
    
    # Fetch channel if not in cache
    channel = bot.get_channel(channel_id)
    if channel is None:
        channel = await bot.fetch_channel(channel_id)
    
    # Add error handling
    if channel is None:
        print(f"Error: Could not find channel with ID {channel_id}")
        return

    while not bot.is_closed():
        tracked_products = data.load_tracked_products()
        scraper = Scraper()
        
        if not tracked_products:
            await channel.send("📭 No products are being tracked yet.")
        else:
            await channel.send(f"📅 **Daily price check – {datetime.now().strftime('%d/%m/%Y')}**")

            for url, old_data in tracked_products.items():
                new_data = scraper.get_data(url)
                if not new_data:
                    await channel.send(f"⚠️ Could not fetch data for {old_data['product_name']}")
                    continue

                old_price = float(old_data["price"])
                new_price = float(new_data["price"])
                diff = new_price - old_price

                if diff == 0:
                    emoji = "➡️"
                    change_text = "No change"
                elif diff > 0:
                    emoji = "🔺"
                    change_text = f"Price increased by {old_data['currency']}{abs(diff):.2f}"
                else:
                    emoji = "🟢"
                    change_text = f"Price decreased by {old_data['currency']}{abs(diff):.2f}"

                await channel.send(
                    f"{emoji} **{new_data['product_name']}**\n"
                    f"Old: {old_data['currency']}{old_price:.2f} → New: {new_data['currency']}{new_price:.2f}\n"
                    f"{change_text}\n{url}\n"
                )
                tracked_products[url] = new_data
                await asyncio.sleep(3)

            data.save_tracked_products(tracked_products)
            await channel.send("✅ Daily update completed!")
        
        await asyncio.sleep(Config.UPDATE_INTERVAL_SECONDS)


if __name__ == "__main__":
    # Validate configuration before starting
    try:
        Config.validate()
        print("🚀 Starting Discord Price Tracker Bot...")
        bot.run(Config.BOT_TOKEN)
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
    except Exception as e:
        print(f"❌ Failed to start bot: {e}")