import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    
    # Discord Settings
    BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
    CHANNEL_ID = os.getenv("CHANNEL_ID")
    COMMAND_PREFIX = os.getenv("COMMAND_PREFIX", "!")
    
    # Bot Settings
    MAX_TRACKED_PRODUCTS = int(os.getenv("MAX_TRACKED_PRODUCTS", "5"))
    UPDATE_INTERVAL_SECONDS = os.getenv("UPDATE_INTERVAL_HOURS")
    
    @classmethod
    def validate(cls):
        if not cls.BOT_TOKEN:
            raise ValueError("DISCORD_BOT_TOKEN not found in environment variables")
        if not cls.CHANNEL_ID:
            raise ValueError("CHANNEL_ID not found in environment variables")
        try:
            int(cls.CHANNEL_ID)
        except ValueError:
            raise ValueError("CHANNEL_ID must be a valid integer")