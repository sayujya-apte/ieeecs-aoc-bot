# Diffs the leaderboard to find new completions
def get_new_stars(previous: dict, current: dict) -> list[dict]:
    previous_members = previous.get("members", {})
    current_members = current.get("members", {})

    achievements = []

    for member_id, member in current_members.items():
        old_member = previous_members.get(member_id, {})

        old_completions = old_member.get("completion_day_level", {})
        new_completions = member.get("completion_day_level", {})

        for day, parts in new_completions.items():
            old_parts = old_completions.get(day, {})

            for part in parts:
                if part not in old_parts:
                    achievements.append({
                        "member_id": member_id,
                        "name": member.get("name") or f"User #{member_id}",
                        "day": int(day),
                        "part": int(part),
                    })

    return achievements

# Formats congratulations messages
def format_congratulations(achievements: list[dict]) -> str:
    lines = [
        "🎄 **Congratulations!** 🎄",
        "",
    ]

    achievements = achievements[::-1]

    for achievement in achievements:
        lines.append(
            f"**{achievement['name']}** solved "
            f"**Day {achievement['day']} Part {achievement['part']}**!"
        )

    lines.append("\n⠀ ")

    return "\n".join(lines)
