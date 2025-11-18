"""Main entry point for Discord-GitHub Sync Bot."""
import asyncio
import logging
import uvicorn
from src.bot import SyncBot
from src.bot.commands import setup_commands
from src.github import GitHubClient
from src.sync import SyncEngine
from src.webhooks import create_app
from src.utils import setup_logging
from src.config import Config

logger = logging.getLogger(__name__)


async def main():
    """Main application entry point."""
    # Setup logging
    setup_logging()
    logger.info("Starting Discord-GitHub Sync Bot...")

    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return

    # Initialize bot
    bot = SyncBot()
    setup_commands(bot)

    # Initialize GitHub client
    github_client = GitHubClient()

    # Initialize sync engine (will be set after bot starts)
    sync_engine = None

    # Create webhook server
    # Note: bot.db will be initialized in bot.on_ready(), and sync_engine in initialize_sync_engine()
    app = create_app(bot_instance=bot, db_instance=None, sync_engine=None)

    # Start webhook server in background
    config = uvicorn.Config(
        app,
        host=Config.WEBHOOK_HOST,
        port=Config.WEBHOOK_PORT,
        log_level="info"
    )
    server = uvicorn.Server(config)

    async def run_webhook_server():
        """Run the webhook server."""
        try:
            await server.serve()
        except asyncio.CancelledError:
            logger.info("Webhook server shutting down...")
            raise

    # Start both bot and webhook server concurrently
    async def run_bot():
        """Run the Discord bot."""
        try:
            # Wait for bot to be ready
            await bot.start(Config.DISCORD_BOT_TOKEN)
        except asyncio.CancelledError:
            logger.info("Bot task cancelled, shutting down...")
        except KeyboardInterrupt:
            logger.info("Bot interrupted, shutting down...")
        finally:
            if not bot.is_closed():
                await bot.close()

    async def initialize_sync_engine():
        """Initialize sync engine after bot is ready."""
        try:
            # Wait for bot to be ready
            await bot.wait_until_ready()

            # Initialize sync engine
            # Pass None for db - SyncEngine will use bot.db dynamically
            nonlocal sync_engine
            sync_engine = SyncEngine(bot, None, github_client)

            # Update references in bot and webhook app
            bot.sync_engine = sync_engine
            app.state.sync_engine = sync_engine
            # No need to set app.state.db - handlers use bot.db directly

            logger.info("Sync engine initialized")
        except asyncio.CancelledError:
            logger.info("Sync engine initialization cancelled")
            raise

    # Run everything concurrently
    try:
        await asyncio.gather(
            run_bot(),
            run_webhook_server(),
            initialize_sync_engine(),
            return_exceptions=False
        )
    except (KeyboardInterrupt, asyncio.CancelledError):
        logger.info("Received shutdown signal, cleaning up...")
        # Gracefully shutdown the server
        server.should_exit = True
        # Give tasks a moment to clean up
        await asyncio.sleep(0.5)
    finally:
        # Ensure bot is closed
        if not bot.is_closed():
            await bot.close()
        logger.info("Cleanup complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
