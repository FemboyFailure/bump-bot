# Discord Bump Bot

Small Python bot that sends a bump message (default: `/bump`) to a configured channel every 2 hours.

## Files
- `bot.py` - main bot implementation
- `requirements.txt` - Python dependencies
- `.env.example` - example environment variables

## Setup

1. Create a bot in the Discord Developer Portal, copy its token, and invite it to your server with permission to send messages in the target channel.
2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Create a `.env` file or set environment variables in your OS. See `.env.example` for the keys. You can create a `.env` file and use a tool like `python-dotenv` or set variables in your shell.

Required variables:
- `DISCORD_TOKEN` - your bot token
- `CHANNEL_ID` - numeric ID of the channel to post into

Optional:
- `BUMP_MESSAGE` - text to send (default: `/bump`)

## Notes

- Discord now uses application commands (slash commands) for many bots. Sending the text `/bump` as a message will work if the target bump service listens for plain messages containing `/bump`. If it expects an interaction (registered slash command) from a specific application, this approach won't trigger it. In that case you would need to integrate with the API of the service or emulate an interaction (advanced).
- The bot uses a background task that runs every 2 hours. On start it waits until connected to Discord and then begins the loop.

## Run

Set environment variables then run:

```powershell
python bot.py
```
