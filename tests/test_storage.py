from datetime import date

import pytest

import storage as s


def test_load_progress_creates_empty_file(data_dir):
    assert s.load_progress() == {"weeks": {}, "notes": {}}
    assert (data_dir / "progress.json").exists()


@pytest.mark.usefixtures("data_dir")
def test_save_then_load_round_trip():
    progress = {"weeks": {"1": {"t1": True}}, "notes": {"1": "good week"}}
    s.save_progress(progress)
    assert s.load_progress() == progress


@pytest.mark.usefixtures("data_dir")
def test_load_plan():
    assert s.load_plan()["cycle_name"] == "Test cycle"


@pytest.mark.parametrize(
    ("today", "raw", "clamped"),
    [
        (date(2027, 1, 1), 0, 1),  # before the cycle starts
        (date(2027, 1, 4), 1, 1),  # first day
        (date(2027, 1, 11), 2, 2),  # start of week 2
        (date(2027, 3, 28), 12, 12),  # last day of week 12
        (date(2027, 4, 5), 14, 12),  # after the cycle
    ],
)
def test_week_numbers(plan, today, raw, clamped):
    assert s.raw_week(plan, today) == raw
    assert s.current_week(plan, today) == clamped


def test_week_dates(plan):
    assert s.week_dates(plan, 2) == (date(2027, 1, 11), date(2027, 1, 17))


def test_tactics_for_week(plan):
    assert [t["id"] for _, t in s.tactics_for_week(plan, 1)] == ["t1", "t3"]
    assert [t["id"] for _, t in s.tactics_for_week(plan, 2)] == ["t1", "t2"]
    assert [t["id"] for _, t in s.tactics_for_week(plan, 5)] == ["t1"]


def test_week_score(plan):
    progress = {"weeks": {"2": {"t1": True, "t2": False}}, "notes": {}}
    assert s.week_score(plan, progress, 2) == (1, 2, 0.5)


def test_week_score_with_nothing_planned():
    plan = {"start_date": "2027-01-04", "goals": []}
    assert s.week_score(plan, {"weeks": {}}, 1) == (0, 0, None)


def test_goal_progress(plan):
    progress = {"weeks": {"1": {"t1": True}, "2": {"t1": True, "t2": True}}, "notes": {}}
    # Weeks 1-3: t1 x3 + t2 x2 = 5 planned, 3 done.
    assert s.goal_progress(progress, plan["goals"][0], 3) == (3, 5)
