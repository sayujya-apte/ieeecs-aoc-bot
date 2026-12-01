from bot.client import bot
from bot.config import TOKEN

if __name__ == "__main__":
    if not TOKEN:
        raise ValueError("Missing DISCORD_TOKEN in environment.")

    bot.run(TOKEN)