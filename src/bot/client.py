"""Discord bot client implementation."""
import discord
from discord.ext import commands
import logging
from typing import Optional
from ..config import Config
from ..database import Database

logger = logging.getLogger(__name__)


class SyncBot(discord.Bot):
    """Discord bot for syncing with GitHub issues."""

    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True

        super().__init__(
            intents=intents,
            debug_guilds=[int(Config.DISCORD_GUILD_ID)] if Config.DISCORD_GUILD_ID else None
        )

        self.db: Optional[Database] = None
        self.github_client = None  # Will be set later
        self.sync_engine = None  # Will be set later

    async def on_ready(self):
        """Called when the bot is ready."""
        logger.info(f"Bot logged in as {self.user.name} ({self.user.id})")
        logger.info(f"Connected to {len(self.guilds)} guilds")

        # Initialize database
        if not self.db:
            self.db = Database()
            await self.db.connect()
            logger.info("Database connected")

    async def on_message(self, message: discord.Message):
        """Handle incoming messages."""
        # Ignore bot messages
        if message.author.bot:
            return

        # Only process messages in forum threads
        if not isinstance(message.channel, discord.Thread):
            return

        # Check if this is a parent forum channel
        if not message.channel.parent or not isinstance(message.channel.parent, discord.ForumChannel):
            return

        # Process the message for syncing
        await self._handle_forum_message(message)

    async def _handle_forum_message(self, message: discord.Message):
        """Handle a message in a forum thread."""
        thread_id = str(message.channel.id)

        # Check if database is ready
        if not self.db:
            logger.warning("Database not initialized yet")
            return

        # Check if this thread is mapped to a GitHub issue
        mapping = await self.db.get_mapping_by_thread(thread_id)

        if mapping:
            # Sync to GitHub
            if self.sync_engine:
                await self.sync_engine.sync_discord_to_github(message, mapping)
            else:
                logger.warning("Sync engine not initialized")

    async def close(self):
        """Clean up resources."""
        if self.db:
            await self.db.close()
        await super().close()
