"""Command-line entry point for the Meeting Action Extractor."""
"""Command-line entry point for the Meeting Action-Item Extractor."""

from google.genai import errors
import json
from pydantic import ValidationError

import argparse
import sys
from pathlib import Path


sys.path.insert(
    0,
    str(Path(__file__).resolve().parent / "src")
)

from meeting_extractor.extractor import extract_action_items


def main():
    parser = argparse.ArgumentParser(
        description="Extract action items from meeting transcripts."
    )

    parser.add_argument(
        "transcript_file",
        type=Path,
        help="Path to a meeting transcript text file."
    )
    parser.add_argument(
    "--output",
    type=Path,
    help="Optional path to save extracted action items as JSON."
    )

    args = parser.parse_args()
    try:
        transcript = args.transcript_file.read_text(
            encoding="utf-8"
        )

    except FileNotFoundError:
        parser.error(
            f"Transcript file not found: {args.transcript_file}"
    )

    try:
        result = extract_action_items(transcript)

    except errors.APIError as e:
        parser.error(
            f"Gemini API error ({e.code}): {e.message}"
        )
    except json.JSONDecodeError as e:
        parser.error(
            f"Gemini returned invalid JSON "
            f"(line {e.lineno}, column {e.colno}): {e.msg}"
        )

    except ValidationError as e:
        parser.error(
            f"Gemini response failed schema validation: {e.error_count()} error(s)"
        )

    except ValueError as e:
        parser.error(str(e))

    json_output = result.model_dump_json(indent=4)

    if args.output:
        try:
            args.output.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            args.output.write_text(
                json_output,
                encoding="utf-8"
            )

        except OSError as e:
            parser.error(f"Could not save JSON output: {e}")

        print(f"Results saved to: {args.output}")

    else:
        print(json_output)



if __name__ == "__main__":
    main()