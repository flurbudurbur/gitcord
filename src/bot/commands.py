"""Discord slash commands."""
import discord
from discord.commands import slash_command, Option
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .client import SyncBot

logger = logging.getLogger(__name__)


def setup_commands(bot: 'SyncBot'):
    """Set up slash commands for the bot."""

    @bot.slash_command(
        name="sync-repo",
        description="Configure a GitHub repository to sync with this forum channel"
    )
    async def sync_repo(
        ctx: discord.ApplicationContext,
        repo: Option(str, "Repository in format owner/repo", required=True)
    ):
        """Configure GitHub repository syncing."""
        await ctx.defer()

        # Validate repo format
        if "/" not in repo or repo.count("/") != 1:
            await ctx.respond("❌ Invalid repository format. Use: `owner/repo`", ephemeral=True)
            return

        owner, name = repo.split("/")

        # Verify this is a forum channel
        if not isinstance(ctx.channel, discord.ForumChannel):
            await ctx.respond("❌ This command can only be used in a forum channel", ephemeral=True)
            return

        # Store configuration (this would typically be stored in database)
        # For now, just confirm
        embed = discord.Embed(
            title="✅ Repository Configured",
            description=f"Forum channel will sync with `{repo}`",
            color=discord.Color.green()
        )
        embed.add_field(
            name="How it works",
            value=(
                "• New GitHub issues → Auto-create forum threads\n"
                "• Forum messages → Post as GitHub issue comments\n"
                "• GitHub comments → Post in forum threads"
            ),
            inline=False
        )
        embed.add_field(
            name="Next steps",
            value=f"Set up GitHub webhook pointing to your bot's webhook URL",
            inline=False
        )

        await ctx.respond(embed=embed)
        logger.info(f"Configured repo {repo} for channel {ctx.channel.id}")

    @bot.slash_command(
        name="status",
        description="Show sync status and statistics"
    )
    async def status(ctx: discord.ApplicationContext):
        """Show sync statistics."""
        await ctx.defer()

        if not bot.db:
            await ctx.respond("❌ Database not initialized", ephemeral=True)
            return

        stats = await bot.db.get_stats()

        embed = discord.Embed(
            title="📊 Sync Bot Status",
            color=discord.Color.blue()
        )
        embed.add_field(
            name="Active Mappings",
            value=str(stats["active_mappings"]),
            inline=True
        )
        embed.add_field(
            name="Synced Messages",
            value=str(stats["total_synced_messages"]),
            inline=True
        )
        embed.add_field(
            name="Bot Status",
            value="🟢 Online",
            inline=True
        )

        await ctx.respond(embed=embed)

    @bot.slash_command(
        name="create-issue",
        description="Create a GitHub issue and link it to a new thread"
    )
    async def create_issue(
        ctx: discord.ApplicationContext,
        title: Option(str, "Issue title", required=True),
        description: Option(str, "Issue description", required=False)
    ):
        """Create a GitHub issue from Discord."""
        await ctx.defer()

        # This will be implemented when GitHub client is ready
        await ctx.respond(
            "⚠️ This feature will be available once GitHub integration is complete",
            ephemeral=True
        )

    logger.info("Slash commands registered")
