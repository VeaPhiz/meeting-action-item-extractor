"""Transcript extraction logic."""
import json

from pydantic import ValidationError
from meeting_extractor.schemas import MeetingActionItems
from google.genai import errors

def extract_action_items(transcript: str):
    """Extract action items from a meeting transcript using Gemini API."""
    from dotenv import load_dotenv
    from google import genai
    import os

    from meeting_extractor.prompts import EXTRACTION_PROMPT

    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key or not api_key.strip():
        raise ValueError("GEMINI_API_KEY is missing. Check your .env file.")

    client = genai.Client(api_key=api_key)

    prompt = EXTRACTION_PROMPT.format(
        text=transcript
    )

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
    except errors.APIError as e:
        print("\n=== GEMINI API ERROR ===")
        print(f"Source: Gemini API")
        print(f"Type: {type(e).__name__}")
        print(f"Code: {e.code}")
        print(f"Status: {e.status}")
        print(f"Message: {e.message}")

        raise
    try:    
        data = json.loads(response.text)
    except json.JSONDecodeError as e:
        print("\n=== JSON PARSING ERROR ===")
        print("Source: Gemini Response")
        print(f"Type: {type(e).__name__}")
        print("Message: Gemini returned invalid JSON.")
        print(f"Details: {e.msg}")
        print(f"Line: {e.lineno}")
        print(f"Column: {e.colno}")

        raise

    try:
        validated_result = MeetingActionItems.model_validate(data)

    except ValidationError as e:
        print("\n=== PYDANTIC VALIDATION ERROR ===")
        print("Source: Gemini Response Schema")
        print(f"Type: {type(e).__name__}")
        print("Message: Gemini returned data that does not match our schema.")
        print(f"Details: {e}")

        raise
    return validated_result

