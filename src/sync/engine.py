"""Core sync engine for bidirectional Discord-GitHub synchronization."""
import discord
import logging
from typing import Optional, Dict, Any
from .formatters import DiscordToGitHubFormatter, GitHubToDiscordFormatter
from ..database import Database
from ..github import GitHubClient
from ..config import Config

logger = logging.getLogger(__name__)


class SyncEngine:
    """Handles bidirectional synchronization between Discord and GitHub."""

    def __init__(self, bot, db: Optional[Database], github_client: GitHubClient):
        self.bot = bot
        # Store database reference - will use bot.db dynamically if db is None
        self._db = db
        self.github = github_client
        self.discord_formatter = DiscordToGitHubFormatter()
        self.github_formatter = GitHubToDiscordFormatter()

    @property
    def db(self) -> Database:
        """Get database instance, preferring bot.db if available."""
        return self.bot.db if self.bot.db else self._db

    async def sync_discord_to_github(self, message: discord.Message, mapping: Dict[str, Any]):
        """
        Sync a Discord message to GitHub as an issue comment.

        Args:
            message: Discord message object
            mapping: Database mapping record
        """
        try:
            message_id = str(message.id)

            # Check if already synced (prevent infinite loops)
            if await self.db.is_message_synced(message_id):
                logger.debug(f"Message {message_id} already synced, skipping")
                return

            # Convert message to GitHub format
            github_body = self.discord_formatter.convert(message)

            # Post comment to GitHub
            comment = self.github.create_comment(
                owner=mapping["github_repo_owner"],
                name=mapping["github_repo_name"],
                issue_number=mapping["github_issue_number"],
                body=github_body
            )

            # Record the sync (origin = discord)
            await self.db.add_synced_message(
                message_id=message_id,
                origin="discord",
                mapping_id=mapping["id"],
                content=message.content
            )

            # Also record the GitHub comment ID to prevent echo
            await self.db.add_synced_message(
                message_id=str(comment.id),
                origin="discord",
                mapping_id=mapping["id"],
                content=github_body
            )

            logger.info(
                f"Synced Discord message {message_id} to GitHub "
                f"issue #{mapping['github_issue_number']}"
            )

        except Exception as e:
            logger.error(f"Failed to sync Discord message to GitHub: {e}", exc_info=True)

    async def sync_github_comment_to_discord(
        self,
        repo_owner: str,
        repo_name: str,
        issue_number: int,
        comment_id: int,
        comment_body: str,
        comment_author: str
    ):
        """
        Sync a GitHub comment to Discord thread.

        Args:
            repo_owner: Repository owner
            repo_name: Repository name
            issue_number: Issue number
            comment_id: Comment ID
            comment_body: Comment body
            comment_author: Comment author username
        """
        try:
            comment_id_str = str(comment_id)

            # Check if already synced (prevent infinite loops)
            if await self.db.is_message_synced(comment_id_str):
                logger.debug(f"Comment {comment_id_str} already synced, skipping")
                return

            # Find the mapping
            mapping = await self.db.get_mapping_by_issue(repo_owner, repo_name, issue_number)

            if not mapping:
                logger.warning(
                    f"No mapping found for issue #{issue_number} in {repo_owner}/{repo_name}"
                )
                return

            # Get the Discord thread
            thread_id = int(mapping["discord_thread_id"])
            thread = self.bot.get_channel(thread_id)

            if not thread:
                logger.error(f"Could not find Discord thread {thread_id}")
                return

            # Convert comment to Discord format
            comment_url = f"https://github.com/{repo_owner}/{repo_name}/issues/{issue_number}#issuecomment-{comment_id}"
            discord_content = self.github_formatter.convert_comment(
                body=comment_body,
                author=comment_author,
                comment_url=comment_url
            )

            # Post to Discord
            discord_message = await thread.send(discord_content)

            # Record the sync (origin = github)
            await self.db.add_synced_message(
                message_id=comment_id_str,
                origin="github",
                mapping_id=mapping["id"],
                content=comment_body
            )

            # Also record the Discord message ID to prevent echo
            await self.db.add_synced_message(
                message_id=str(discord_message.id),
                origin="github",
                mapping_id=mapping["id"],
                content=discord_content
            )

            logger.info(
                f"Synced GitHub comment {comment_id} to Discord thread {thread_id}"
            )

        except Exception as e:
            logger.error(f"Failed to sync GitHub comment to Discord: {e}", exc_info=True)

    async def sync_github_issue_to_discord(
        self,
        repo_owner: str,
        repo_name: str,
        issue_number: int,
        issue_title: str,
        issue_body: str,
        issue_url: str,
        issue_author: Optional[str] = None
    ):
        """
        Create a Discord thread for a new GitHub issue.

        Args:
            repo_owner: Repository owner
            repo_name: Repository name
            issue_number: Issue number
            issue_title: Issue title
            issue_body: Issue body
            issue_url: Issue URL
            issue_author: Issue author username
        """
        try:
            # Check if mapping already exists
            existing = await self.db.get_mapping_by_issue(repo_owner, repo_name, issue_number)
            if existing:
                logger.info(f"Mapping already exists for issue #{issue_number}")
                return

            # Get the forum channel
            if not Config.DISCORD_FORUM_CHANNEL_ID:
                logger.error("DISCORD_FORUM_CHANNEL_ID not configured")
                return

            forum_channel = self.bot.get_channel(int(Config.DISCORD_FORUM_CHANNEL_ID))

            if not forum_channel or not isinstance(forum_channel, discord.ForumChannel):
                logger.error(f"Forum channel not found or invalid: {Config.DISCORD_FORUM_CHANNEL_ID}")
                return

            # Create embed for the issue
            embed = self.github_formatter.convert_issue(
                title=issue_title,
                body=issue_body,
                author=issue_author or "unknown",
                issue_number=issue_number,
                issue_url=issue_url
            )

            # Create thread name
            thread_name = self.github_formatter.truncate_for_thread_name(
                f"[#{issue_number}] {issue_title}"
            )

            # Create the thread
            thread = await forum_channel.create_thread(
                name=thread_name,
                content=f"New issue from GitHub: {issue_url}",
                embed=embed
            )

            # Create mapping
            await self.db.create_mapping(
                discord_thread_id=str(thread.id),
                github_repo_owner=repo_owner,
                github_repo_name=repo_name,
                github_issue_number=issue_number
            )

            logger.info(
                f"Created Discord thread {thread.id} for "
                f"GitHub issue #{issue_number} in {repo_owner}/{repo_name}"
            )

        except Exception as e:
            logger.error(f"Failed to create Discord thread for GitHub issue: {e}", exc_info=True)
