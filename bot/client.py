import asyncio
import discord
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
from discord.ext import commands, tasks

from bot.config import TARGET_CHANNEL_ID, AOC_EVENT_YEAR
from bot.leaderboard import (
    fetch_leaderboard,
    format_standings_message,
    cache_leaderboard,
    load_cached_leaderboard,
)
from bot.tracker import (
    get_new_stars,
    format_congratulations,
)
from bot.puzzles import (
    fetch_puzzle_title,
    load_announced_puzzles,
    save_announced_puzzles,
    format_puzzle_announcement,
)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

EST = ZoneInfo("America/New_York")

# Fetches the channel to post messages in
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

# Fetches initial leaderboard upon start, sends it as a message in channel, and caches it for diffing
async def initialize_leaderboard():
    channel = await get_target_channel()

    if channel is None:
        return

    try:
        current = await fetch_leaderboard()
        cache_leaderboard(current)

        await channel.send(
            f"**🎄 IEEE-CS Advent Of Code Leaderboard 🎄**\n"
            f"{format_standings_message(current)}"
        )

        print("Initial leaderboard posted successfully.")

    except Exception as err:
        print(f"Error initializing leaderboard: {err}")

# Polls and diffs leaderboard every 60s, checks for changes, and congratulates people and posts updated leaderboards
@tasks.loop(seconds=60)
async def poll_leaderboard():
    try:
        current = await fetch_leaderboard()
        previous = load_cached_leaderboard()

        if previous is None:
            cache_leaderboard(current)
            return

        achievements = get_new_stars(previous, current)

        if achievements:
            channel = await get_target_channel()

            if channel is not None:
                await channel.send(
                    format_congratulations(achievements)
                )

                await channel.send(
                    f"**📊 Updated Leaderboard 📊**\n"
                    f"{format_standings_message(current)}"
                )

                print(
                    f"Announced {len(achievements)} new achievement(s)."
                )

        cache_leaderboard(current)

    except Exception as err:
        print(f"Error polling AoC leaderboard: {err}")

# Announce when a new puzzle is released
async def announce_puzzle(day: int):
    announced = load_announced_puzzles()

    if day in announced:
        return

    try:
        title = await fetch_puzzle_title(day)

        if title is None:
            print(f"Day {day} puzzle is not available yet.")
            return

        channel = await get_target_channel()

        if channel is None:
            return

        await channel.send(
            format_puzzle_announcement(day, title)
        )

        announced.add(day)
        save_announced_puzzles(announced)

        print(f"Announced AoC Day {day}: {title}")

    except Exception as err:
        print(f"Error announcing AoC Day {day}: {err}")

# Only poll when it is around the puzzle release time i.e. midnight EST
async def puzzle_release_scheduler():
    while True:
        now = datetime.now(EST)

        if now.year == AOC_EVENT_YEAR and now.month == 12:
            if now.day <= 25:
                await announce_puzzle(now.day)

        # Calculate the next midnight in New York time.
        tomorrow = now.date() + timedelta(days=1)

        next_release = datetime.combine(
            tomorrow,
            time.min,
            tzinfo=EST,
        )

        delay = (next_release - now).total_seconds()

        print(
            f"Next puzzle check scheduled for "
            f"{next_release.strftime('%Y-%m-%d %H:%M:%S %Z')}"
        )

        await asyncio.sleep(delay)

@poll_leaderboard.before_loop
async def before_leaderboard():
    await bot.wait_until_ready()

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s).")
    except Exception as err:
        print(f"Error syncing slash commands: {err}")

    print(f"Logged in as {bot.user} (ID: {bot.user.id})")

    if not poll_leaderboard.is_running():
        await initialize_leaderboard()
        poll_leaderboard.start()

    # Start the daily puzzle scheduler only once.
    if not hasattr(bot, "puzzle_scheduler"):
        bot.puzzle_scheduler = asyncio.create_task(
            puzzle_release_scheduler()
        )

@bot.command()
async def ping(ctx):
    await ctx.send("Pong!")

# Command to look at the leaderboard 
@bot.tree.command(
    name="leaderboard",
    description="Post the latest AoC leaderboard",
)
async def leaderboard_cmd(interaction: discord.Interaction):
    await interaction.response.defer(thinking=True)

    try:
        current = await fetch_leaderboard()
        cache_leaderboard(current)

        await interaction.followup.send(
            f"**🎄 IEEE-CS Advent Of Code Leaderboard 🎄**\n"
            f"{format_standings_message(current)}"
        )

    except Exception as err:
        print(f"Error fetching leaderboard: {err}")

        await interaction.followup.send(
            "Failed to fetch the leaderboard. Please try again.",
            ephemeral=True,
        )
