import json
from pathlib import Path

import pytest

import storage

SAMPLE_PLAN = {
    "cycle_name": "Test cycle",
    "start_date": "2027-01-04",
    "goals": [
        {
            "id": "g1",
            "title": "Run",
            "tactics": [
                {"id": "t1", "text": "Run 3x", "weeks": "all"},
                {"id": "t2", "text": "Long run", "weeks": [2, 3]},
            ],
        },
        {
            "id": "g2",
            "title": "Read",
            "tactics": [{"id": "t3", "text": "Read daily", "weeks": [1]}],
        },
    ],
}


@pytest.fixture
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point storage at a temp folder holding SAMPLE_PLAN and no progress yet."""
    plan_file = tmp_path / "plan.json"
    plan_file.write_text(json.dumps(SAMPLE_PLAN), encoding="utf-8")
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(storage, "PLAN_FILE", plan_file)
    monkeypatch.setattr(storage, "PROGRESS_FILE", tmp_path / "progress.json")
    return tmp_path


@pytest.fixture
def plan() -> dict:
    return json.loads(json.dumps(SAMPLE_PLAN))
