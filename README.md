# IEEE-CS Advent of Code Bot

The IEEE-CS Advent of Code Bot is a discord bot created specifically for tracking private leaderboards and puzzles for the Advent of Code contest.

### Functionalities
1. Fetches the leaderboard from the AoC API
2. Polls the leaderboard every 60s and tracks if any user has solved a new problem
3. If a user solves a new problem, will congratulate them in the channel and post an updated leaderboard
4. Fetches new problems as soon as they release around midnight EST
5. Can post the current leaderboard on demand using `/leaderboard` command

### Environment Variables
1. `DISCORD_TOKEN`: Application token that is required to access the discord bot
2. `CHANNEL_ID`: The ID of the channel in which the bot is to automatically make posts
3. `AOC_SESSION`: Session token used by AoC for auth
4. `AOC_LEADERBOARD_URL`: URL of the private leaderboard, with a `.json` suffix
5. `AOC_EVENT_YEAR`: The year of the ongoing event (currently 2026)
6. `USER_AGENT`: Recommended by AoC to identify the requests as bot requests