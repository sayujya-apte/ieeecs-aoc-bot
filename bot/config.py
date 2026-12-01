import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
AOC_SESSION = os.getenv("AOC_SESSION")
LEADERBOARD_URL = os.getenv("AOC_LEADERBOARD_URL")

USER_AGENT = os.getenv("USER_AGENT", "ieeecs-aoc-bot (sayujyaapte@gmail.com)")

AOC_EVENT_YEAR = int(
    os.getenv("AOC_EVENT_YEAR", "2026")
)

TARGET_CHANNEL_ID = os.getenv("CHANNEL_ID", "")

CACHE_FILE = "leaderboard_cache.cache"
PUZZLE_STATE_FILE = "announced_puzzles.json"