"""Transcript extraction logic."""
import json
from meeting_extractor.schemas import MeetingActionItems

def extract_action_items(transcript: str):
    """Extract action items from a meeting transcript using Gemini API."""
    from dotenv import load_dotenv
    from google import genai
    import os

    from meeting_extractor.prompts import EXTRACTION_PROMPT

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)

    prompt = EXTRACTION_PROMPT.format(
        text=transcript
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    data = json.loads(response.text)

    validated_result = MeetingActionItems.model_validate(
    data
)

    return validated_result

