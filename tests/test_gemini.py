# Tests for Gemini integration.

import sys
from pathlib import Path
import os

sys.path.append(
    str(Path(__file__).resolve().parent.parent / "src")
)

from dotenv import load_dotenv
from google import genai

from meeting_extractor.prompts import EXTRACTION_PROMPT

with open(
    "sample_data/transcript_2.txt",
    "r",
    encoding="utf-8"
) as file:
    transcript = file.read()

prompt = EXTRACTION_PROMPT.format(
    text=transcript
)



load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt
)

print("\n=== RESPONSE ===\n")
print(response.text)

""" #Prompt used for the response.
print("\n\n----- PROMPT SENT TO GEMINI -----\n")
print(prompt)
"""