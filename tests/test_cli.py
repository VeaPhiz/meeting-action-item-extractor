import subprocess
import sys
from pathlib import Path
import json
import run

from meeting_extractor.schemas import MeetingActionItems

def test_missing_transcript_file():
    project_root = Path(__file__).resolve().parent.parent

    result = subprocess.run(
        [
            sys.executable,
            str(project_root / "run.py"),
            "sample_data/nonexistent_file.txt"
        ],
        cwd=project_root,
        capture_output=True,
        text=True
    )

    assert result.returncode != 0
    assert "Transcript file not found" in result.stderr

def test_empty_transcript_file(tmp_path):
    project_root = Path(__file__).resolve().parent.parent

    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")

    result = subprocess.run(
        [
            sys.executable,
            str(project_root / "run.py"),
            str(empty_file)
        ],
        cwd=project_root,
        capture_output=True,
        text=True
    )

    assert result.returncode != 0
    assert "Transcript cannot be empty" in result.stderr

def test_json_export(tmp_path, monkeypatch):
    transcript_file = tmp_path / "meeting.txt"
    transcript_file.write_text(
        "John will prepare the budget report.",
        encoding="utf-8"
    )

    output_file = tmp_path / "results" / "output.json"

    fake_result = MeetingActionItems.model_validate({
        "action_items": [
            {
                "owner": "John",
                "task": "Prepare the budget report",
                "priority": None,
                "deadline": None
            }
        ]
    })

    monkeypatch.setattr(
        run,
        "extract_action_items",
        lambda transcript: fake_result
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run.py",
            str(transcript_file),
            "--output",
            str(output_file)
        ]
    )

    run.main()

    assert output_file.exists()

    saved_data = json.loads(
        output_file.read_text(encoding="utf-8")
    )

    assert len(saved_data["action_items"]) == 1
    assert saved_data["action_items"][0]["owner"] == "John"
    assert saved_data["action_items"][0]["task"] == "Prepare the budget report"
