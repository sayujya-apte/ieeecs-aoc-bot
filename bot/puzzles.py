import json
import os
import aiohttp
from bs4 import BeautifulSoup

from bot.config import (
    AOC_EVENT_YEAR,
    PUZZLE_STATE_FILE,
    USER_AGENT
)

async def fetch_puzzle_title(day: int) -> str | None:
    url = f"https://adventofcode.com/{AOC_EVENT_YEAR}/day/{day}"

    headers = {
        "User-Agent": USER_AGENT
    }

    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(
        headers=headers,
        timeout=timeout,
    ) as session:
        async with session.get(url) as response:

            if response.status == 404:
                return None

            response.raise_for_status()
            html = await response.text()

    soup = BeautifulSoup(html, "html.parser")

    heading = soup.select_one("article h2")

    if heading is None:
        return None

    title = heading.get_text(" ", strip=True)

    title = title.strip("-").strip()

    return title or None

def load_announced_puzzles() -> set[int]:
    if not os.path.exists(PUZZLE_STATE_FILE):
        return set()

    try:
        with open(PUZZLE_STATE_FILE, "r", encoding="utf-8") as file:
            return set(json.load(file))
    except (json.JSONDecodeError, TypeError):
        print("Warning: Could not read puzzle announcement cache.")
        return set()

def save_announced_puzzles(days: set[int]) -> None:
    with open(PUZZLE_STATE_FILE, "w", encoding="utf-8") as file:
        json.dump(sorted(days), file, indent=2)

def format_puzzle_announcement(day: int, title: str) -> str:
    puzzle_url = (
        f"https://adventofcode.com/{AOC_EVENT_YEAR}/day/{day}"
    )

    return (
        f"🎄 **Advent of Code — Day {day} puzzle has been released!** 🎄\n\n"
        f"**Today's puzzle:** {title}\n\n"
        f"Time to put your problem-solving skills to work!\n\n"
        f"🔗 {puzzle_url}"
    )
