"""FastAPI webhook server."""
from fastapi import FastAPI, Request, Header, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import logging
from typing import Optional
from .validators import validate_github_signature
from .handlers import handle_github_event
from ..config import Config

logger = logging.getLogger(__name__)


def create_app(bot_instance=None, db_instance=None, sync_engine=None):
    """Create FastAPI application."""
    app = FastAPI(title="Discord-GitHub Sync Bot Webhook Server")

    # Store references to bot and database
    app.state.bot = bot_instance
    app.state.db = db_instance
    app.state.sync_engine = sync_engine

    @app.get("/")
    async def root():
        """Health check endpoint."""
        return {"status": "ok", "service": "discord-github-sync-bot"}

    @app.get("/health")
    async def health():
        """Detailed health check."""
        return {
            "status": "healthy",
            "bot_connected": app.state.bot is not None and app.state.bot.is_ready() if app.state.bot else False,
            "database_connected": app.state.db is not None
        }

    @app.post("/webhooks/github")
    async def github_webhook(
        request: Request,
        background_tasks: BackgroundTasks,
        x_github_event: Optional[str] = Header(None),
        x_github_delivery: Optional[str] = Header(None),
        x_hub_signature_256: Optional[str] = Header(None)
    ):
        """Handle GitHub webhook events."""
        # Validate headers
        if not x_github_event:
            raise HTTPException(status_code=400, detail="Missing X-GitHub-Event header")

        if not x_hub_signature_256:
            raise HTTPException(status_code=401, detail="Missing signature")

        # Get request body
        body = await request.body()

        # Validate signature
        if not validate_github_signature(body, x_hub_signature_256, Config.GITHUB_WEBHOOK_SECRET):
            logger.warning(f"Invalid webhook signature for delivery {x_github_delivery}")
            raise HTTPException(status_code=401, detail="Invalid signature")

        # Parse JSON
        try:
            payload = await request.json()
        except Exception as e:
            logger.error(f"Failed to parse webhook payload: {e}")
            raise HTTPException(status_code=400, detail="Invalid JSON payload")

        # Log the event
        logger.info(f"Received GitHub webhook: {x_github_event} (delivery: {x_github_delivery})")

        # Handle ping event
        if x_github_event == "ping":
            logger.info("Received GitHub ping event")
            return {"message": "pong"}

        # Process event in background
        background_tasks.add_task(
            handle_github_event,
            event_type=x_github_event,
            payload=payload,
            delivery_id=x_github_delivery,
            bot=app.state.bot,
            db=app.state.db,
            sync_engine=app.state.sync_engine
        )

        # Return immediately
        return {"status": "accepted"}

    return app
