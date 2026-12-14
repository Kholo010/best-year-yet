"""Data loading, saving and score calculations for the 12 Week Year tracker."""

import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
PLAN_FILE = DATA_DIR / "plan.json"
PROGRESS_FILE = DATA_DIR / "progress.json"

WEEKS_IN_CYCLE = 12
TARGET_SCORE = 0.85


def load_plan() -> dict:
    """Load the hand-written plan (goals and tactics)."""
    with PLAN_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def load_progress() -> dict:
    """Load tracked progress, creating an empty file if none exists."""
    if not PROGRESS_FILE.exists():
        save_progress({"weeks": {}, "notes": {}})
    with PROGRESS_FILE.open(encoding="utf-8") as f:
        progress = json.load(f)
    progress.setdefault("weeks", {})
    progress.setdefault("notes", {})
    return progress


def save_progress(progress: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    with PROGRESS_FILE.open("w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2)


def local_today() -> date:
    """Today's date in the machine's local timezone."""
    return datetime.now(UTC).astimezone().date()


def start_date(plan: dict) -> date:
    return date.fromisoformat(plan["start_date"])


def raw_week(plan: dict, today: date | None = None) -> int:
    """Unclamped week number: <1 before the cycle starts, >12 after it ends."""
    today = today or local_today()
    return (today - start_date(plan)).days // 7 + 1


def current_week(plan: dict, today: date | None = None) -> int:
    """Current week number clamped to 1..12."""
    return min(max(raw_week(plan, today), 1), WEEKS_IN_CYCLE)


def week_dates(plan: dict, week: int) -> tuple[date, date]:
    first = start_date(plan) + timedelta(weeks=week - 1)
    return first, first + timedelta(days=6)


def tactic_in_week(tactic: dict, week: int) -> bool:
    weeks = tactic.get("weeks", "all")
    return weeks == "all" or week in weeks


def tactics_for_week(plan: dict, week: int) -> list[tuple[dict, dict]]:
    """List of (goal, tactic) pairs planned for the given week."""
    return [
        (goal, tactic)
        for goal in plan["goals"]
        for tactic in goal["tactics"]
        if tactic_in_week(tactic, week)
    ]


def is_done(progress: dict, week: int, tactic_id: str) -> bool:
    return bool(progress["weeks"].get(str(week), {}).get(tactic_id, False))


def week_score(plan: dict, progress: dict, week: int) -> tuple[int, int, float | None]:
    """Return (done, planned, pct). pct is None when nothing is planned."""
    planned = tactics_for_week(plan, week)
    done = sum(is_done(progress, week, t["id"]) for _, t in planned)
    pct = done / len(planned) if planned else None
    return done, len(planned), pct


def goal_progress(progress: dict, goal: dict, up_to_week: int) -> tuple[int, int]:
    """Completed vs planned tactics for one goal, from week 1 to up_to_week."""
    done = planned = 0
    for week in range(1, up_to_week + 1):
        for tactic in goal["tactics"]:
            if tactic_in_week(tactic, week):
                planned += 1
                done += is_done(progress, week, tactic["id"])
    return done, planned
