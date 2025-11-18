"""Database connection and management."""
import aiosqlite
import hashlib
import time
from pathlib import Path
from typing import Optional, List, Dict, Any
from ..config import Config


class Database:
    """SQLite database manager."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection: Optional[aiosqlite.Connection] = None

    async def connect(self):
        """Initialize database connection and schema."""
        self._connection = await aiosqlite.connect(self.db_path)
        self._connection.row_factory = aiosqlite.Row
        await self._init_schema()

    async def _init_schema(self):
        """Initialize database schema."""
        schema_path = Path(__file__).parent / "schema.sql"
        async with self._connection.cursor() as cursor:
            with open(schema_path, "r") as f:
                await cursor.executescript(f.read())
        await self._connection.commit()

    async def close(self):
        """Close database connection."""
        if self._connection:
            await self._connection.close()

    # Mapping operations
    async def create_mapping(
        self,
        discord_thread_id: str,
        github_repo_owner: str,
        github_repo_name: str,
        github_issue_number: int
    ) -> int:
        """Create a new thread-issue mapping."""
        async with self._connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO mappings (
                    discord_thread_id,
                    github_repo_owner,
                    github_repo_name,
                    github_issue_number,
                    created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (discord_thread_id, github_repo_owner, github_repo_name, github_issue_number, int(time.time()))
            )
            await self._connection.commit()
            return cursor.lastrowid

    async def get_mapping_by_thread(self, discord_thread_id: str) -> Optional[Dict[str, Any]]:
        """Get mapping by Discord thread ID."""
        async with self._connection.cursor() as cursor:
            await cursor.execute(
                "SELECT * FROM mappings WHERE discord_thread_id = ? AND is_active = 1",
                (discord_thread_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def get_mapping_by_issue(
        self,
        github_repo_owner: str,
        github_repo_name: str,
        github_issue_number: int
    ) -> Optional[Dict[str, Any]]:
        """Get mapping by GitHub issue."""
        async with self._connection.cursor() as cursor:
            await cursor.execute(
                """
                SELECT * FROM mappings
                WHERE github_repo_owner = ?
                AND github_repo_name = ?
                AND github_issue_number = ?
                AND is_active = 1
                """,
                (github_repo_owner, github_repo_name, github_issue_number)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def delete_mapping(self, discord_thread_id: str):
        """Soft delete a mapping."""
        async with self._connection.cursor() as cursor:
            await cursor.execute(
                "UPDATE mappings SET is_active = 0 WHERE discord_thread_id = ?",
                (discord_thread_id,)
            )
            await self._connection.commit()

    # Synced message operations
    async def add_synced_message(
        self,
        message_id: str,
        origin: str,
        mapping_id: int,
        content: str
    ) -> bool:
        """Add a synced message record. Returns False if already exists."""
        content_hash = hashlib.sha256(content.encode()).hexdigest()

        try:
            async with self._connection.cursor() as cursor:
                await cursor.execute(
                    """
                    INSERT INTO synced_messages (
                        message_id,
                        origin,
                        mapping_id,
                        content_hash,
                        created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (message_id, origin, mapping_id, content_hash, int(time.time()))
                )
                await self._connection.commit()
                return True
        except aiosqlite.IntegrityError:
            # Message already synced
            return False

    async def is_message_synced(self, message_id: str) -> bool:
        """Check if a message has already been synced."""
        async with self._connection.cursor() as cursor:
            await cursor.execute(
                "SELECT 1 FROM synced_messages WHERE message_id = ?",
                (message_id,)
            )
            return await cursor.fetchone() is not None

    async def get_message_origin(self, message_id: str) -> Optional[str]:
        """Get the origin platform of a message."""
        async with self._connection.cursor() as cursor:
            await cursor.execute(
                "SELECT origin FROM synced_messages WHERE message_id = ?",
                (message_id,)
            )
            row = await cursor.fetchone()
            return row["origin"] if row else None

    async def cleanup_old_messages(self, days: int = 30):
        """Clean up synced messages older than specified days."""
        cutoff_time = int(time.time()) - (days * 24 * 60 * 60)
        async with self._connection.cursor() as cursor:
            await cursor.execute(
                "DELETE FROM synced_messages WHERE created_at < ?",
                (cutoff_time,)
            )
            await self._connection.commit()

    # Statistics
    async def get_stats(self) -> Dict[str, int]:
        """Get sync statistics."""
        async with self._connection.cursor() as cursor:
            # Active mappings
            await cursor.execute("SELECT COUNT(*) as count FROM mappings WHERE is_active = 1")
            active_mappings = (await cursor.fetchone())["count"]

            # Total synced messages
            await cursor.execute("SELECT COUNT(*) as count FROM synced_messages")
            total_messages = (await cursor.fetchone())["count"]

            return {
                "active_mappings": active_mappings,
                "total_synced_messages": total_messages
            }
