import json
import os
import aiohttp

from bot.config import (
    AOC_SESSION,
    LEADERBOARD_URL,
    USER_AGENT,
    CACHE_FILE,
)

# GETs leaderboard from AoC API
async def fetch_leaderboard() -> dict:
    if not AOC_SESSION or not LEADERBOARD_URL:
        raise ValueError(
            "Missing AOC_SESSION or AOC_LEADERBOARD_URL in environment."
        )

    headers = {
        "Cookie": f"session={AOC_SESSION}",
        "User-Agent": USER_AGENT,
    }

    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(
        headers=headers,
        timeout=timeout,
    ) as session:
        async with session.get(LEADERBOARD_URL) as response:
            response.raise_for_status()
            return await response.json()

# Formats the leaderboard
def format_standings_message(data: dict) -> str:
    members = list(data.get("members", {}).values())

    members.sort(
        key=lambda member: (
            -int(member.get("local_score", 0)),
            -int(member.get("stars", 0)),
            str(member.get("name") or f"User #{member.get('id')}"),
        )
    )

    rows = []

    for idx, member in enumerate(members[:15], start=1):
        raw_name = str(
            member.get("name") or f"User #{member.get('id')}"
        )

        name = raw_name if len(raw_name) <= 18 else raw_name[:17] + "…"
        score = int(member.get("local_score", 0))
        stars = "*" * int(member.get("stars", 0))

        rows.append((idx, name, score, stars))

    name_width = max(
        len("Player"),
        *(len(row[1]) for row in rows)
    )
    score_width = max(
        len("Score"),
        *(len(str(row[2])) for row in rows)
    )
    stars_width = max(
        len("Stars"),
        *(len(row[3]) for row in rows)
    )

    header = (
        f"{'#':>2}  {'Player':<{name_width}}  "
        f"{'Score':>{score_width}}  {'Stars':>{stars_width}}"
    )

    lines = [header, "-" * len(header)]

    for idx, name, score, stars in rows:
        lines.append(
            f"{idx:>2}  {name:<{name_width}}  "
            f"{score:>{score_width}}  {stars:>{stars_width}}"
        )

    table = "```\n" + "\n".join(lines) + "\n```"

    return f"{table}\n⠀ "

# Loads cached leaderboard
def load_cached_leaderboard() -> dict | None:
    if not os.path.exists(CACHE_FILE):
        return None

    with open(CACHE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)

# Saves leaderboard cache
def cache_leaderboard(data: dict) -> None:
    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
