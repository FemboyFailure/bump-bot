import os
import logging
from datetime import datetime
from typing import Optional

import discord
from discord.ext import tasks, commands

LOG = logging.getLogger('bump_bot')
logging.basicConfig(level=logging.INFO)


def get_env_var(name: str, default: Optional[str] = None) -> str:
    val = os.getenv(name, default)
    if val is None:
        raise RuntimeError(f"Environment variable {name} is required")
    return val


# Try to load a local .env automatically if python-dotenv is installed.
try:
    from dotenv import load_dotenv

    load_dotenv(override=False)
    LOG.info('Loaded .env (if present)')
except Exception:
    # dotenv is optional; continue if not installed
    pass

# Configuration via environment variables
TOKEN = os.getenv('DISCORD_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID')
BUMP_MESSAGE = os.getenv('BUMP_MESSAGE', '/bump')

if TOKEN is None or CHANNEL_ID is None:
    LOG.error('Please set DISCORD_TOKEN and CHANNEL_ID environment variables (see README).')
    raise SystemExit(1)

try:
    CHANNEL_ID = int(CHANNEL_ID)
except ValueError:
    LOG.error('CHANNEL_ID must be an integer (the Discord channel id).')
    raise


intents = discord.Intents.default()
bot = commands.Bot(command_prefix='!', intents=intents)


@bot.event
async def on_ready():
    LOG.info(f'Logged in as {bot.user} (id: {bot.user.id})')
    if not bump_task.is_running():
        LOG.info('Starting bump task...')
        bump_task.start()


@tasks.loop(hours=2.0)
async def bump_task():
    """Send the bump message to the configured channel every 2 hours.

    Notes:
    - This bot simply sends the configured text (default: "/bump").
      If the target bump service exposes a slash-only command, sending
      the text may not trigger it. See README for details.
    """
    try:
        channel = bot.get_channel(CHANNEL_ID) or await bot.fetch_channel(CHANNEL_ID)
        if channel is None:
            LOG.error('Could not find channel with id %s', CHANNEL_ID)
            return

        LOG.info('Sending bump message to channel %s at %s', CHANNEL_ID, datetime.utcnow().isoformat())
        await channel.send(BUMP_MESSAGE)

    except Exception as exc:
        LOG.exception('Error while sending bump message: %s', exc)


@bump_task.before_loop
async def before_bump_task():
    # Wait until the bot is ready before starting the loop
    await bot.wait_until_ready()
    LOG.info('bump_task will now run every 2 hours (first run after startup).')


def main():
    try:
        bot.run(TOKEN)
    except KeyboardInterrupt:
        LOG.info('Shutting down')


if __name__ == '__main__':
    main()
