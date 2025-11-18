# Quick Start

Get the bot running in 3 commands:

## Windows

```bash
# 1. Run setup (creates venv, installs dependencies)
setup.bat

# 2. Edit .env file with your tokens
notepad .env

# 3. Run the bot
run.bat
```

## Linux/macOS

```bash
# 1. Run setup (creates venv, installs dependencies)
chmod +x setup.sh run.sh
./setup.sh

# 2. Edit .env file with your tokens
nano .env

# 3. Run the bot
./run.sh
```

## What You Need

Before running, have these ready:

1. **Discord Bot Token** - Get from https://discord.com/developers/applications
2. **Discord Guild ID** - Right-click your server, "Copy ID" (enable Developer Mode)
3. **Discord Forum Channel ID** - Right-click forum channel, "Copy ID"
4. **GitHub Token** - Get from https://github.com/settings/tokens?type=beta
5. **Webhook Secret** - Generate with: `python -c "import secrets; print(secrets.token_hex(32))"`

Put all of these in your `.env` file.

## Testing Locally

1. Install ngrok: https://ngrok.com/download
2. Run: `ngrok http 8000`
3. Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
4. Add webhook to GitHub repo:
   - Go to repo → Settings → Webhooks → Add webhook
   - Payload URL: `https://your-ngrok-url.ngrok.io/webhooks/github`
   - Content type: `application/json`
   - Secret: Your webhook secret from `.env`
   - Events: Issues, Issue comments

## Test It

1. Create a GitHub issue → Discord thread appears
2. Comment in Discord thread → Comment appears on GitHub
3. Comment on GitHub issue → Comment appears in Discord thread

Done! 🎉

For detailed setup instructions, see [SETUP_GUIDE.md](SETUP_GUIDE.md)
