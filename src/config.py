"""Configuration management for the Discord-GitHub sync bot."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration."""

    # Discord
    DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
    DISCORD_GUILD_ID = os.getenv("DISCORD_GUILD_ID")
    DISCORD_FORUM_CHANNEL_ID = os.getenv("DISCORD_FORUM_CHANNEL_ID")

    # GitHub
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
    GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")
    DEFAULT_GITHUB_REPO_OWNER = os.getenv("DEFAULT_GITHUB_REPO_OWNER", "")
    DEFAULT_GITHUB_REPO_NAME = os.getenv("DEFAULT_GITHUB_REPO_NAME", "")

    # Webhook Server
    WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "0.0.0.0")
    WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "8000"))

    # Database
    DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "./data/sync.db"))

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls):
        """Validate required configuration."""
        required = {
            "DISCORD_BOT_TOKEN": cls.DISCORD_BOT_TOKEN,
            "GITHUB_TOKEN": cls.GITHUB_TOKEN,
            "GITHUB_WEBHOOK_SECRET": cls.GITHUB_WEBHOOK_SECRET,
        }

        missing = [key for key, value in required.items() if not value]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

        return True

# Validate on import
Config.validate()
