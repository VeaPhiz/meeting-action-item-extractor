"""Prompt templates used by the extractor."""

EXTRACTION_PROMPT = """
You are an AI assistant that extracts action items from meeting transcripts.

Your task is to identify every actionable task mentioned.

For each action item extract:
- owner
- task
- priority
- deadline

Rules:
- If the owner is not mentioned, return null.
- If the priority is not mentioned, return null.
- If the deadline is not mentioned, return null.
- Do not invent or guess information.
- Extract only genuine action items.
- Return ONLY valid JSON.
- Do not include explanations or markdown.

Expected format:

{{
  "action_items": [
    {{
      "owner": "Alice",
      "task": "Update project documentation",
      "priority": "High",
      "deadline": "Next Monday"
    }}
  ]
}}


Transcript:

{text}
"""