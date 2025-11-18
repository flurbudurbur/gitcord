"""Data models for database records."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class ThreadIssueMapping:
    """Represents a Discord thread to GitHub issue mapping."""
    id: int
    discord_thread_id: str
    github_repo_owner: str
    github_repo_name: str
    github_issue_number: int
    created_at: int
    is_active: bool = True

    @property
    def repo_full_name(self) -> str:
        """Get the full repository name."""
        return f"{self.github_repo_owner}/{self.github_repo_name}"


@dataclass
class SyncedMessage:
    """Represents a synced message record."""
    id: int
    message_id: str
    origin: str  # 'discord' or 'github'
    mapping_id: int
    content_hash: str
    created_at: int
