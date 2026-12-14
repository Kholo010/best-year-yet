import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import storage

APP = str(Path(__file__).parent.parent / "app.py")


@pytest.mark.usefixtures("data_dir")
def test_app_renders_three_tabs():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert [t.label for t in at.tabs] == ["📈 Progress", "📅 This Week", "📝 Weekly Review"]


def test_save_review_writes_progress(data_dir):
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.text_area[0].input("Solid week")
    at.button[0].click().run()
    assert not at.exception
    saved = json.loads((data_dir / "progress.json").read_text(encoding="utf-8"))
    week = storage.current_week(storage.load_plan())
    assert saved["notes"][str(week)] == "Solid week"
