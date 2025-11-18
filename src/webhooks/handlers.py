"""GitHub webhook event handlers."""
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


async def handle_github_event(
    event_type: str,
    payload: Dict[str, Any],
    delivery_id: str,
    bot,
    db,
    sync_engine
):
    """
    Handle a GitHub webhook event.

    Args:
        event_type: Type of GitHub event (issues, issue_comment, etc.)
        payload: Event payload
        delivery_id: GitHub delivery ID
        bot: Discord bot instance
        db: Database instance (deprecated, use bot.db)
        sync_engine: Sync engine instance
    """
    try:
        logger.info(f"Processing GitHub event: {event_type}")

        # Check if bot is ready
        if not bot or not bot.is_ready():
            logger.warning(f"Bot not ready yet, ignoring event {delivery_id}")
            return

        # Check if database is available (from bot instance)
        if not bot.db:
            logger.warning(f"Database not initialized yet, ignoring event {delivery_id}")
            return

        # Check if sync engine is initialized
        if not sync_engine:
            logger.warning(f"Sync engine not initialized yet, ignoring event {delivery_id}")
            return

        if event_type == "issues":
            await handle_issue_event(payload, bot, bot.db, sync_engine)
        elif event_type == "issue_comment":
            await handle_issue_comment_event(payload, bot, bot.db, sync_engine)
        else:
            logger.info(f"Ignoring event type: {event_type}")

    except Exception as e:
        logger.error(f"Error handling GitHub event {delivery_id}: {e}", exc_info=True)


async def handle_issue_event(payload: Dict[str, Any], bot, db, sync_engine):
    """Handle GitHub issue events (opened, closed, edited, etc.)."""
    action = payload.get("action")
    issue = payload.get("issue", {})
    repository = payload.get("repository", {})

    issue_number = issue.get("number")
    issue_title = issue.get("title")
    issue_body = issue.get("body", "")
    issue_author = issue.get("user", {}).get("login")
    repo_owner = repository.get("owner", {}).get("login")
    repo_name = repository.get("name")

    logger.info(f"Issue {action}: #{issue_number} in {repo_owner}/{repo_name}")

    if action == "opened":
        # Create Discord thread for new issue
        await sync_engine.sync_github_issue_to_discord(
            repo_owner=repo_owner,
            repo_name=repo_name,
            issue_number=issue_number,
            issue_title=issue_title,
            issue_body=issue_body,
            issue_url=issue.get("html_url"),
            issue_author=issue_author
        )

    elif action in ["edited", "closed", "reopened"]:
        # Update existing thread (future enhancement)
        logger.info(f"Issue {action} event - update handling not yet implemented")


async def handle_issue_comment_event(payload: Dict[str, Any], bot, db, sync_engine):
    """Handle GitHub issue comment events."""
    action = payload.get("action")
    comment = payload.get("comment", {})
    issue = payload.get("issue", {})
    repository = payload.get("repository", {})

    if action != "created":
        logger.info(f"Ignoring comment action: {action}")
        return

    comment_id = comment.get("id")
    comment_body = comment.get("body", "")
    comment_author = comment.get("user", {}).get("login")
    issue_number = issue.get("number")
    repo_owner = repository.get("owner", {}).get("login")
    repo_name = repository.get("name")

    logger.info(f"Comment created on issue #{issue_number} in {repo_owner}/{repo_name}")

    # Sync comment to Discord
    await sync_engine.sync_github_comment_to_discord(
        repo_owner=repo_owner,
        repo_name=repo_name,
        issue_number=issue_number,
        comment_id=comment_id,
        comment_body=comment_body,
        comment_author=comment_author
    )
