"""Transcript extraction logic."""
import json

from pydantic import ValidationError
from meeting_extractor.schemas import MeetingActionItems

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

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    data = json.loads(response.text)

    validated_result = MeetingActionItems.model_validate(data)

    return validated_result
    

