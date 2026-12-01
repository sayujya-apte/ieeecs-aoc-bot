import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
AOC_SESSION = os.getenv("AOC_SESSION")
LEADERBOARD_URL = os.getenv("AOC_LEADERBOARD_URL")
USER_AGENT = os.getenv(
    "AOC_USER_AGENT",
    "ieeecs-aoc-bot (sayujyaapte@gmail.com)"
)

TARGET_CHANNEL_ID = os.getenv("CHANNEL_ID", "")

CACHE_FILE = "leaderboard_cache.cache"