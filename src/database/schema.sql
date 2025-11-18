-- Thread-Issue Mappings
CREATE TABLE IF NOT EXISTS mappings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    discord_thread_id TEXT NOT NULL UNIQUE,
    github_repo_owner TEXT NOT NULL,
    github_repo_name TEXT NOT NULL,
    github_issue_number INTEGER NOT NULL,
    created_at INTEGER NOT NULL,
    is_active INTEGER DEFAULT 1,
    UNIQUE(github_repo_owner, github_repo_name, github_issue_number)
);

-- Synced Messages (for deduplication and loop prevention)
CREATE TABLE IF NOT EXISTS synced_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id TEXT NOT NULL UNIQUE,
    origin TEXT NOT NULL CHECK(origin IN ('discord', 'github')),
    mapping_id INTEGER NOT NULL,
    content_hash TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    FOREIGN KEY (mapping_id) REFERENCES mappings(id) ON DELETE CASCADE
);

-- Indices for performance
CREATE INDEX IF NOT EXISTS idx_thread_lookup ON mappings(discord_thread_id);
CREATE INDEX IF NOT EXISTS idx_issue_lookup ON mappings(github_repo_owner, github_repo_name, github_issue_number);
CREATE INDEX IF NOT EXISTS idx_message_lookup ON synced_messages(message_id);
CREATE INDEX IF NOT EXISTS idx_content_hash ON synced_messages(content_hash);
