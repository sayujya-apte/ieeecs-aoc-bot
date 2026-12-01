import discord
from discord.ext import commands, tasks

from bot.config import TARGET_CHANNEL_ID, CACHE_FILE
from bot.leaderboard import (
    fetch_leaderboard,
    format_standings_message,
    load_cached_leaderboard,
    cache_leaderboard,
)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

async def get_target_channel():
    if TARGET_CHANNEL_ID is None:
        print("Error: CHANNEL_ID is missing or invalid.")
        return None

    channel = bot.get_channel(TARGET_CHANNEL_ID)

    if channel is None:
        try:
            channel = await bot.fetch_channel(TARGET_CHANNEL_ID)
        except discord.DiscordException as err:
            print(f"Error fetching channel: {err}")
            return None

    return channel

@tasks.loop(seconds=60)
async def refresh_cache_task():
    try:
        data = await fetch_leaderboard()
        cache_leaderboard(data)
    except Exception as err:
        print(f"Error fetching AoC leaderboard: {err}")

@tasks.loop(seconds=10)
async def post_leaderboard_task():
    channel = await get_target_channel()

    if channel is None:
        return

    cached = load_cached_leaderboard()

    if not cached:
        try:
            cached = await fetch_leaderboard()
            cache_leaderboard(cached)
        except Exception as err:
            print(f"Error fetching initial leaderboard: {err}")
            return

    await channel.send(format_standings_message(cached))

@refresh_cache_task.before_loop
@post_leaderboard_task.before_loop
async def before_tasks():
    await bot.wait_until_ready()

@bot.event
async def on_ready():
    await bot.tree.sync()

    print(f"Logged in as {bot.user} (ID: {bot.user.id})")

    if not refresh_cache_task.is_running():
        refresh_cache_task.start()

    if not post_leaderboard_task.is_running():
        post_leaderboard_task.start()

@bot.command()
async def ping(ctx):
    await ctx.send("Pong!")

@bot.tree.command(
    name="leaderboard",
    description="Show current AoC private leaderboard standings",
)
async def leaderboard_cmd(interaction: discord.Interaction):
    cached = load_cached_leaderboard()

    if not cached:
        await interaction.response.send_message(
            "Leaderboard cache is empty right now. Try again in a moment.",
            ephemeral=True,
        )
        return

    await interaction.response.send_message(
        format_standings_message(cached)
    )
