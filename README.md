# Discord-GitHub Sync Bot

A Python bot that bidirectionally syncs Discord forum channels with GitHub issues, similar to how DiscordSRV operates for Minecraft.

## Features

- **Bidirectional Sync**: Sync messages between Discord and GitHub in real-time
- **New Issue → Thread**: Automatically create Discord forum threads when GitHub issues are opened
- **Thread Messages → Comments**: Post Discord messages as GitHub issue comments
- **GitHub Comments → Discord**: Send GitHub comments to Discord threads
- **Infinite Loop Prevention**: Smart origin tracking prevents message loops
- **Format Conversion**: Automatically converts Discord ↔ GitHub markdown formats
- **Attachment Support**: Syncs attachments between platforms
- **Rate Limiting**: Built-in rate limiting with exponential backoff

## Architecture

```
Discord Forum Thread ←→ GitHub Issue
     Messages       ←→ Issue Comments
```

### Tech Stack

- **Discord**: py-cord (modern Discord API wrapper)
- **GitHub**: PyGithub (GitHub API client)
- **Webhooks**: FastAPI (async webhook server)
- **Database**: SQLite (thread-issue mappings & sync tracking)
- **Python**: 3.10+

## Installation

### Prerequisites

- Python 3.10 or higher (3.13 supported with development py-cord)
- Discord bot token
- GitHub personal access token or GitHub App credentials
- GitHub webhook secret

> **Note for Python 3.13 users**: The project uses py-cord development version for Python 3.13 compatibility. See [PYTHON_313_NOTES.md](PYTHON_313_NOTES.md) for details.

### Setup

1. **Clone the repository**

```bash
git clone <repository-url>
cd gitSyncBot
```

2. **Run setup script (Recommended)**

**Windows:**
```bash
setup.bat
```

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

This will create a virtual environment, install dependencies, and create your `.env` file.

**Or manually:**

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows: venv\Scripts\activate.bat
# Linux/macOS: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create config file
cp .env.example .env
```

3. **Configure environment variables**

Edit `.env`:

```env
# Discord Configuration
DISCORD_BOT_TOKEN=your_discord_bot_token_here
DISCORD_GUILD_ID=your_discord_server_id
DISCORD_FORUM_CHANNEL_ID=your_forum_channel_id

# GitHub Configuration
GITHUB_TOKEN=your_github_token_here
GITHUB_WEBHOOK_SECRET=your_webhook_secret_here

# Webhook Server
WEBHOOK_HOST=0.0.0.0
WEBHOOK_PORT=8000

# Database
DATABASE_PATH=./data/sync.db

# Logging
LOG_LEVEL=INFO
```

## Discord Bot Setup

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to "Bot" section and create a bot
4. Copy the bot token to `DISCORD_BOT_TOKEN`
5. Enable these Privileged Gateway Intents:
   - Message Content Intent
   - Server Members Intent (optional)
6. Go to OAuth2 → URL Generator
7. Select scopes:
   - `bot`
   - `applications.commands`
8. Select bot permissions:
   - View Channels
   - Send Messages
   - Create Public Threads
   - Send Messages in Threads
   - Embed Links
   - Attach Files
   - Read Message History
   - Add Reactions
   - Manage Channels (for creating threads)
9. Copy the generated URL and invite the bot to your server
10. Create a **Forum Channel** in your Discord server
11. Copy the forum channel ID to `DISCORD_FORUM_CHANNEL_ID`

## GitHub Setup

### Option 1: Personal Access Token (Simple)

1. Go to GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens
2. Click "Generate new token"
3. Set:
   - Name: "Discord Sync Bot" (or something descriptive)
   - Expiration: Custom (90 days recommended)
   - Repository access: Select repositories to sync
   - Permissions:
     - Issues: Read and write
     - Metadata: Read (auto-granted)
4. Generate and copy token to `GITHUB_TOKEN`

### Option 2: GitHub App (Recommended for Production)

1. Go to GitHub Settings → Developer settings → GitHub Apps
2. Create a new GitHub App
3. Configure:
   - Webhook URL: `https://your-domain.com/webhooks/github`
   - Webhook secret: Generate and copy to `GITHUB_WEBHOOK_SECRET`
   - Permissions:
     - Issues: Read & write
     - Metadata: Read
   - Subscribe to events:
     - Issues
     - Issue comments
4. Install the app on repositories you want to sync
5. Generate a private key and configure for authentication

## Webhook Setup

### Development (Local Testing with ngrok)

```bash
# Install ngrok
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
# Use this as your webhook URL: https://abc123.ngrok.io/webhooks/github
```

### Production

Deploy to a server with a public IP/domain and configure:

1. Set up reverse proxy (nginx, Caddy, etc.) with HTTPS
2. Point GitHub webhook to: `https://your-domain.com/webhooks/github`
3. Ensure webhook secret matches `GITHUB_WEBHOOK_SECRET`

### Configure GitHub Webhook

1. Go to your GitHub repository → Settings → Webhooks → Add webhook
2. Payload URL: `https://your-domain.com/webhooks/github`
3. Content type: `application/json`
4. Secret: Your `GITHUB_WEBHOOK_SECRET`
5. Select events:
   - Issues
   - Issue comments
6. Save webhook

## Usage

### Start the Bot

**Using Python script (Recommended, platform-agnostic):**

```bash
python run.py
```

**Or manually:**

```bash
# Activate virtual environment
# Windows: venv\Scripts\activate.bat
# Linux/macOS: source venv/bin/activate

# Run the bot
python main.py
```

This starts both:

- Discord bot (connects to Discord)
- Webhook server (listens for GitHub events on port 8000)

### Discord Commands

#### `/sync-repo <owner/repo>`

Configure a GitHub repository to sync with the forum channel.

```sh
/sync-repo microsoft/vscode
```

#### `/status`

Show sync statistics and bot status.

#### `/create-issue <title> [description]`

Create a GitHub issue from Discord (coming soon).

### How It Works

1. **GitHub Issue Created** → Bot creates Discord forum thread
2. **Message in Discord Thread** → Bot posts as GitHub issue comment
3. **Comment on GitHub Issue** → Bot posts in Discord thread

### Loop Prevention

The bot prevents infinite loops using:

- **Origin tracking**: Marks messages with their source (Discord/GitHub)
- **Message deduplication**: Stores synced message IDs in database
- **Content hashing**: Detects duplicate content

## Database

The bot uses SQLite for storing:

- **Thread-Issue Mappings**: Links Discord threads to GitHub issues
- **Synced Messages**: Tracks which messages have been synced (prevents loops)

Database location: `./data/sync.db` (configurable)

### Schema

```sql
-- Thread to Issue mapping
CREATE TABLE mappings (
    discord_thread_id TEXT PRIMARY KEY,
    github_repo_owner TEXT,
    github_repo_name TEXT,
    github_issue_number INTEGER
);

-- Synced messages (deduplication)
CREATE TABLE synced_messages (
    message_id TEXT PRIMARY KEY,
    origin TEXT,  -- 'discord' or 'github'
    mapping_id INTEGER,
    content_hash TEXT,
    created_at INTEGER
);
```

## Development

### Project Structure

```file
gitSyncBot/
├── src/
│   ├── bot/           # Discord bot (py-cord)
│   │   ├── client.py
│   │   └── commands.py
│   ├── github/        # GitHub API wrapper
│   │   └── client.py
│   ├── webhooks/      # FastAPI webhook server
│   │   ├── server.py
│   │   ├── handlers.py
│   │   └── validators.py
│   ├── sync/          # Sync engine
│   │   ├── engine.py
│   │   └── formatters.py
│   ├── database/      # Database layer
│   │   ├── connection.py
│   │   ├── models.py
│   │   └── schema.sql
│   ├── utils/         # Utilities
│   │   ├── logger.py
│   │   └── retry.py
│   └── config.py      # Configuration
├── main.py            # Entry point
└── requirements.txt
```

### Running Tests

```bash
pytest
```

## Troubleshooting

### Bot not responding to commands

- Verify bot token is correct
- Ensure bot has proper permissions in Discord
- Check bot is in the correct guild
- Verify `DISCORD_GUILD_ID` is set (for development)

### Webhook not receiving events

- Verify webhook URL is publicly accessible
- Check webhook secret matches
- Test webhook with GitHub's "Recent Deliveries"
- Check firewall/network settings

### Messages not syncing

- Check logs for errors
- Verify database is accessible
- Ensure bot has permissions in forum channel
- Verify GitHub token has proper permissions and exists

### Infinite loop detected

- Check database for duplicate message IDs
- Verify origin tracking is working
- Clear `synced_messages` table if needed

## Rate Limits

### GitHub API

- **Authenticated**: 5,000 requests/hour
- **GitHub App**: 15,000 requests/hour

### Discord API

- **Messages**: 50 per channel per second
- **Webhooks**: ~5 per 2 seconds

The bot includes built-in rate limiting and exponential backoff.

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Support

For issues and questions:

- Open an issue on GitHub
- Check existing issues for solutions

## Roadmap

- [ ] Support for issue labels and milestones
- [ ] Reaction syncing (Discord reactions ↔ GitHub reactions)
- [ ] Support for pull requests
- [ ] User mapping (Discord users ↔ GitHub users)
- [ ] Rich embeds for GitHub events
- [ ] Command to manually trigger sync
- [ ] Admin dashboard
- [ ] Docker deployment support
- [ ] Multiple repository support per forum channel

## Acknowledgments

Inspired by DiscordSRV for Minecraft.

Built with:

- [py-cord](https://github.com/Pycord-Development/pycord)
- [PyGithub](https://github.com/PyGithub/PyGithub)
- [FastAPI](https://github.com/tiangolo/fastapi)
