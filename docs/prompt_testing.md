# Meeting Action Extraction Evaluation

## Purpose

This document records prompt-engineering experiments and extraction results for the Meeting Action-Item Extractor project.

The goal is to verify that the model:

- Extracts action items accurately
- Preserves ownership correctly
- Does not invent information
- Returns structured JSON output
- Uses prompt examples only as formatting guidance

---

# Test Case 1 - Basic Extraction

## Transcript

```text
John will prepare the budget report by Friday.

Sarah should contact the client.

The website needs updating before launch.
```

## Expected Behaviour

- Extract 3 action items
- Assign John correctly
- Assign Sarah correctly
- Return null owner for the website task
- Do not invent priorities

## Result

```json
{
  "action_items": [
    {
      "owner": "John",
      "task": "Prepare the budget report",
      "priority": null,
      "deadline": "Friday"
    },
    {
      "owner": "Sarah",
      "task": "Contact the client",
      "priority": null,
      "deadline": null
    },
    {
      "owner": null,
      "task": "Update the website",
      "priority": null,
      "deadline": "Before launch"
    }
  ]
}
```

## Evaluation

✅ Passed

Observations:

- All action items were identified correctly.
- Missing information was returned as null.
- No hallucinated priorities were introduced.

---

# Test Case 2 - Example Leakage Test

## Goal

Verify that the example JSON included in the prompt is treated as formatting guidance rather than source data.

## Example Used In Prompt

```json
{
  "action_items": [
    {
      "owner": "Alice",
      "task": "Update project documentation",
      "priority": "High",
      "deadline": "Next Monday"
    }
  ]
}
```

## Transcript

```text
John will prepare the budget report by Friday.

Sarah should contact the client.

The website needs updating before launch.
```

## Result

```json
{
  "action_items": [
    {
      "owner": "John",
      "task": "Prepare the budget report",
      "priority": null,
      "deadline": "Friday"
    },
    {
      "owner": "Sarah",
      "task": "Contact the client",
      "priority": null,
      "deadline": null
    },
    {
      "owner": null,
      "task": "Update the website",
      "priority": null,
      "deadline": "Before launch"
    }
  ]
}
```

## Evaluation

✅ Passed

Observations:

- The model ignored Alice, the example task, and the example deadline.
- Information was extracted exclusively from the transcript.
- The example successfully provided formatting guidance without contaminating the extraction.

---

# Test Case 3 - Ownership Ambiguity

## Goal

Verify ownership handling when one participant assists another.

## Transcript

```text
John will make the budget report by next Monday.

Sarah should contact the client.

Alice is going to help John with his task.
```

## Result

```json
{
  "action_items": [
    {
      "owner": "John",
      "task": "Make the budget report",
      "priority": null,
      "deadline": "Next Monday"
    },
    {
      "owner": "Sarah",
      "task": "Contact the client",
      "priority": null,
      "deadline": null
    },
    {
      "owner": "Alice",
      "task": "Help John with his task",
      "priority": null,
      "deadline": null
    }
  ]
}
```

## Evaluation

✅ Passed

Observations:

- Ownership of the budget report remained assigned to John.
- The model did not merge Alice and John into a single owner field.
- The model treated helping John as a separate action item.
- Behaviour is reasonable, although interpretation may depend on project requirements.

---

# Current Conclusions

The current prompt successfully:

- Produces JSON output
- Extracts action items reliably
- Handles missing fields using null values
- Preserves task ownership correctly
- Avoids obvious example leakage

Future evaluation areas:

- Multiple task owners
- Indirect deadlines
- Priority inference
- Contradictory statements
- Non-action meeting discussions
- Long transcripts