"""Message format converters between Discord and GitHub."""
import re
import discord
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


class DiscordToGitHubFormatter:
    """Convert Discord messages to GitHub-compatible markdown."""

    @staticmethod
    def convert(message: discord.Message) -> str:
        """
        Convert a Discord message to GitHub markdown.

        Args:
            message: Discord message object

        Returns:
            GitHub-compatible markdown string
        """
        content = message.content

        # Convert Discord user mentions <@123456> to @username
        # Note: This requires fetching user info, simplified here
        content = re.sub(r'<@!?(\d+)>', r'@user_\1', content)

        # Convert Discord channel mentions <#123456> to #channel-name
        content = re.sub(r'<#(\d+)>', r'#channel_\1', content)

        # Convert Discord spoilers ||text|| to GitHub details/summary
        content = re.sub(
            r'\|\|(.*?)\|\|',
            r'<details><summary>Spoiler</summary>\n\n\1\n\n</details>',
            content,
            flags=re.DOTALL
        )

        # Code blocks are mostly compatible, but ensure backtick fences are preserved
        # Discord and GitHub both use ``` for code blocks

        # Add author attribution
        author_line = f"**{message.author.display_name}** via Discord\n\n"

        # Handle attachments
        if message.attachments:
            attachments_text = "\n\n**Attachments:**\n"
            for attachment in message.attachments:
                # For images, embed them
                if attachment.content_type and attachment.content_type.startswith("image/"):
                    attachments_text += f"![{attachment.filename}]({attachment.url})\n"
                else:
                    attachments_text += f"- [{attachment.filename}]({attachment.url})\n"
            content += attachments_text

        return author_line + content

    @staticmethod
    def convert_plain(content: str, author_name: str) -> str:
        """
        Convert plain text content without message object.

        Args:
            content: Plain text content
            author_name: Name of the author

        Returns:
            Formatted markdown
        """
        author_line = f"**{author_name}** (from Discord):\n\n"
        return author_line + content


class GitHubToDiscordFormatter:
    """Convert GitHub content to Discord-compatible format."""

    @staticmethod
    def convert_comment(body: str, author: str, comment_url: Optional[str] = None) -> str:
        """
        Convert GitHub comment to Discord format.

        Args:
            body: Comment body (markdown)
            author: GitHub username
            comment_url: URL to the comment

        Returns:
            Discord-formatted string
        """
        # Discord supports most markdown, but has some differences

        # Convert @mentions (keep as-is, but could map to Discord users)
        # For now, just preserve GitHub mentions

        # Handle code blocks (generally compatible)

        # Create header with author info
        header = f"**@{author}**"
        if comment_url:
            header += f" [via GitHub](<{comment_url}>)"
        else:
            header += " via GitHub"
        header += "\n"

        # Truncate if too long (Discord has 2000 char limit)
        max_body_length = 1800  # Leave room for header
        if len(body) > max_body_length:
            body = body[:max_body_length] + "\n\n*[Message truncated]*"

        return header + body

    @staticmethod
    def convert_issue(
        title: str,
        body: str,
        author: str,
        issue_number: int,
        issue_url: str
    ) -> discord.Embed:
        """
        Convert GitHub issue to Discord embed.

        Args:
            title: Issue title
            body: Issue body
            author: GitHub username
            issue_number: Issue number
            issue_url: URL to the issue

        Returns:
            Discord Embed object
        """
        embed = discord.Embed(
            title=f"Issue #{issue_number}: {title}",
            url=issue_url,
            description=body[:4000] if body else "*No description provided*",
            color=discord.Color.green()
        )

        embed.set_author(name=f"@{author}")
        embed.set_footer(text=f"GitHub Issue #{issue_number}")

        return embed

    @staticmethod
    def truncate_for_thread_name(title: str, max_length: int = 100) -> str:
        """
        Truncate title for use as Discord thread name.

        Args:
            title: Original title
            max_length: Maximum length (Discord limit is 100)

        Returns:
            Truncated title
        """
        if len(title) <= max_length:
            return title

        return title[:max_length - 3] + "..."
