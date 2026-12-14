# Tests for Gemini integration.
import json
import sys
from pathlib import Path

sys.path.append(
    str(Path(__file__).resolve().parent.parent / "src")
)

from meeting_extractor.extractor import extract_action_items

with open(
    "sample_data/transcript_1.txt",
    "r",
    encoding="utf-8"
) as file:
    transcript = file.read()

result = extract_action_items(transcript)
print(type(result))

print(
    result.model_dump_json(
        indent=4
    )
)

"""
print(
    result.model_dump()
)
"""