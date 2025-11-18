# Quick Setup Guide

This guide will help you get the Discord-GitHub Sync Bot running in under 10 minutes.

## Step 1: Install Dependencies

### Automatic Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create a virtual environment (`venv/`)
- Install all dependencies
- Create `.env` file from template

### Manual Setup

If you prefer manual setup:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate.bat
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create config file
cp .env.example .env
```

## Step 2: Create Discord Bot

1. Go to https://discord.com/developers/applications
2. Click "New Application" and name it (e.g., "GitHub Sync")
3. Go to "Bot" tab → Click "Add Bot"
4. Copy the token (you'll need this)
5. Enable these intents:
   - [ ] Message Content Intent
   - [ ] Server Members Intent
6. Go to OAuth2 → URL Generator
7. Select scopes: `bot` and `applications.commands`
8. Select permissions:
   - View Channels
   - Send Messages
   - Create Public Threads
   - Send Messages in Threads
   - Embed Links
   - Attach Files
   - Read Message History
   - Manage Channels
9. Copy the URL and open it to invite bot to your server

## Step 3: Setup Discord Server

1. In your Discord server, create a **Forum Channel**
2. Right-click the forum channel → Copy ID (enable Developer Mode if needed)
3. Right-click your server icon → Copy ID (this is your Guild ID)

## Step 4: Create GitHub Token

1. Go to https://github.com/settings/tokens?type=beta
2. Click "Generate new token"
3. Configure:
   - Name: "Discord Sync Bot"
   - Expiration: 90 days
   - Repository access: Select specific repositories
   - Permissions:
     - Issues: ✅ Read and write
4. Click "Generate token" and copy it

## Step 5: Create Webhook Secret

Generate a random secret (use this command):

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output.

## Step 6: Configure Environment

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
DISCORD_BOT_TOKEN=your_bot_token_from_step_2
DISCORD_GUILD_ID=your_server_id_from_step_3
DISCORD_FORUM_CHANNEL_ID=your_forum_channel_id_from_step_3

GITHUB_TOKEN=your_github_token_from_step_4
GITHUB_WEBHOOK_SECRET=your_secret_from_step_5

WEBHOOK_HOST=0.0.0.0
WEBHOOK_PORT=8000

DATABASE_PATH=./data/sync.db
LOG_LEVEL=INFO
```

## Step 7: Setup Webhook (Local Testing)

For local testing, use ngrok:

```bash
# Install ngrok: https://ngrok.com/download

# Start ngrok
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
```

## Step 8: Configure GitHub Webhook

1. Go to your GitHub repo → Settings → Webhooks → Add webhook
2. Payload URL: `https://your-ngrok-url.ngrok.io/webhooks/github`
3. Content type: `application/json`
4. Secret: Paste your webhook secret from Step 5
5. Events: Select "Let me select individual events"
   - ✅ Issues
   - ✅ Issue comments
6. Click "Add webhook"

## Step 9: Start the Bot

### Using Run Scripts (Recommended)

**Windows:**
```bash
run.bat
```

**Linux/macOS:**
```bash
chmod +x run.sh
./run.sh
```

### Manual Start

```bash
# Activate virtual environment first
# Windows:
venv\Scripts\activate.bat
# Linux/macOS:
source venv/bin/activate

# Run the bot
python main.py
```

You should see:

```log
INFO - Starting Discord-GitHub Sync Bot...
INFO - Bot logged in as YourBot#1234
INFO - Database connected
INFO - Sync engine initialized
```

## Step 10: Test It

### Test 1: Create GitHub Issue

1. Go to your GitHub repo → Issues → New issue
2. Create an issue with title "Test Sync"
3. Check your Discord forum channel → A new thread should appear!

### Test 2: Discord to GitHub

1. In the Discord thread, type a message
2. Check the GitHub issue → Your message should appear as a comment!

### Test 3: GitHub to Discord

1. On GitHub, add a comment to the issue
2. Check Discord → The comment should appear in the thread!

## Troubleshooting

### Bot not starting

- Check `.env` file exists and has all required values
- Verify bot token is correct
- Check Python version (requires 3.10+)

### Webhook not receiving events

- Ensure ngrok is running
- Verify webhook URL is correct
- Check webhook secret matches
- Test webhook in GitHub → Recent Deliveries

### Messages not syncing

- Check bot logs for errors
- Verify bot has permissions in forum channel
- Ensure database file is writable
- Check GitHub token has Issues permissions

## Production Deployment

For production, instead of ngrok:

1. Deploy to a server with public IP
2. Use a domain with HTTPS (Let's Encrypt)
3. Update GitHub webhook URL to your domain
4. Consider using systemd or Docker for process management

## Next Steps

- Use `/sync-repo` command to configure additional repositories
- Check `/status` command for sync statistics
- Read the full README.md for advanced features
- Customize message formatting in `src/sync/formatters.py`

## Need Help?

- Check the logs: Bot prints detailed info about syncing
- Review the full README.md
- Open an issue on GitHub

Happy syncing!
