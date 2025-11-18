"""GitHub API client wrapper."""
from github import Github, GithubException
from github.Issue import Issue
from github.IssueComment import IssueComment
from github.Repository import Repository
import logging
from typing import Optional, List
from ..config import Config

logger = logging.getLogger(__name__)


class GitHubClient:
    """Wrapper for GitHub API operations."""

    def __init__(self, token: Optional[str] = None):
        self.token = token or Config.GITHUB_TOKEN
        self._client = Github(self.token)
        logger.info("GitHub client initialized")

    def get_repo(self, owner: str, name: str) -> Repository:
        """Get a repository by owner and name."""
        try:
            return self._client.get_repo(f"{owner}/{name}")
        except GithubException as e:
            logger.error(f"Failed to get repo {owner}/{name}: {e}")
            raise

    def create_issue(
        self,
        owner: str,
        name: str,
        title: str,
        body: Optional[str] = None,
        labels: Optional[List[str]] = None
    ) -> Issue:
        """Create a new issue in a repository."""
        try:
            repo = self.get_repo(owner, name)
            issue = repo.create_issue(
                title=title,
                body=body or "",
                labels=labels or []
            )
            logger.info(f"Created issue #{issue.number} in {owner}/{name}")
            return issue
        except GithubException as e:
            logger.error(f"Failed to create issue in {owner}/{name}: {e}")
            raise

    def get_issue(self, owner: str, name: str, issue_number: int) -> Issue:
        """Get an issue by number."""
        try:
            repo = self.get_repo(owner, name)
            return repo.get_issue(issue_number)
        except GithubException as e:
            logger.error(f"Failed to get issue #{issue_number} in {owner}/{name}: {e}")
            raise

    def create_comment(
        self,
        owner: str,
        name: str,
        issue_number: int,
        body: str
    ) -> IssueComment:
        """Create a comment on an issue."""
        try:
            issue = self.get_issue(owner, name, issue_number)
            comment = issue.create_comment(body)
            logger.info(f"Created comment on issue #{issue_number} in {owner}/{name}")
            return comment
        except GithubException as e:
            logger.error(f"Failed to create comment on issue #{issue_number}: {e}")
            raise

    def get_issue_comments(
        self,
        owner: str,
        name: str,
        issue_number: int
    ) -> List[IssueComment]:
        """Get all comments on an issue."""
        try:
            issue = self.get_issue(owner, name, issue_number)
            return list(issue.get_comments())
        except GithubException as e:
            logger.error(f"Failed to get comments for issue #{issue_number}: {e}")
            raise

    def update_issue(
        self,
        owner: str,
        name: str,
        issue_number: int,
        title: Optional[str] = None,
        body: Optional[str] = None,
        state: Optional[str] = None
    ):
        """Update an issue."""
        try:
            issue = self.get_issue(owner, name, issue_number)

            if title:
                issue.edit(title=title)
            if body:
                issue.edit(body=body)
            if state:
                issue.edit(state=state)

            logger.info(f"Updated issue #{issue_number} in {owner}/{name}")
        except GithubException as e:
            logger.error(f"Failed to update issue #{issue_number}: {e}")
            raise

    def get_rate_limit(self) -> dict:
        """Get current rate limit status."""
        rate_limit = self._client.get_rate_limit()
        return {
            "core": {
                "remaining": rate_limit.core.remaining,
                "limit": rate_limit.core.limit,
                "reset": rate_limit.core.reset
            }
        }
