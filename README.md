# Meeting Action Extractor

# Meeting Action-Item Extractor

## 1. Introduction

Meetings are commonly used to discuss ongoing work, assign responsibilities, and establish deadlines. However, the information discussed during a meeting is not always organized into a clear list of tasks. As a result, participants may need to review their notes or transcripts to identify what needs to be done, who is responsible, and when the work should be completed.

The **Meeting Action-Item Extractor** is a Python application designed to process a meeting transcript and extract actionable information into a structured JSON format. The application uses the Gemini API to identify tasks and Pydantic to validate the structure of the returned data.

The project was developed as a practical exploration of AI-assisted information extraction, structured output validation, error handling, and automated testing.

## 2. Purpose and Objectives

The main objective is to convert unstructured meeting text into an organized list of action items that can be reviewed or used by other applications.

To achieve this objective, the project aims to:

- Identify tasks mentioned in meeting transcripts.
- Extract the person responsible for each task, when stated.
- Preserve stated deadlines and priorities without inventing missing information.
- Return results in a consistent JSON structure.
- Validate the extracted data before presenting or saving it.
- Provide a command-line interface for processing transcript files.
- Evaluate extraction results against predefined examples.
- Handle invalid input and API or response errors in a controlled way.

## 3. Description of the Proposed Solution

The application receives a text file containing meeting notes or a transcript. The file is read by the command-line interface and passed to the extraction module. A prompt instructs Gemini to identify action items and return structured data.

The returned response is parsed as JSON and validated against Pydantic models. If validation succeeds, the user can view the extracted information in the terminal or save it to a JSON file.

The extraction result uses the following fields:

| Field | Description |
| --- | --- |
| `task` | The action to be completed. Required. |
| `owner` | The person responsible, if specified. |
| `deadline` | The stated deadline, if available. |
| `priority` | The stated priority, if available. |

When an owner, deadline, or priority is not provided, the corresponding value is `null` rather than a guessed value.

### Example

**Transcript:**

> John will prepare the budget report by Friday. Sarah will contact the client. The website needs to be updated before launch.

**Example structured result:**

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

The wording of extracted tasks may vary between model responses. The example illustrates the expected structure.

## 4. System Architecture

The project is divided into modules with separate responsibilities:

- **`run.py`**: Command-line entry point. Reads transcript files, handles user-facing errors, and prints or exports results.
- **`src/meeting_extractor/extractor.py`**: Validates input, prepares the prompt, requests extraction from Gemini, parses JSON, and validates the response.
- **`src/meeting_extractor/prompts.py`**: Stores the extraction instructions sent to the model.
- **`src/meeting_extractor/schemas.py`**: Defines the Pydantic models for action items and their fields.
- **`src/meeting_extractor/evaluator.py`**: Compares extracted results with expected action items.
- **`tests/`**: Contains automated tests for extraction failures and command-line behavior.
- **`sample_data/`**: Contains sample transcripts for manual testing and evaluation.

**Processing sequence:**

1. Read a transcript from a text file.
2. Validate that the transcript contains text and that an API key is available.
3. Send the extraction prompt to Gemini.
4. Parse the model response as JSON.
5. Validate the JSON using Pydantic.
6. Display the validated result or save it to a file.

## 5. Technologies Used

- **Python**: Application logic and command-line interface.
- **Google GenAI SDK and Gemini API**: AI-based extraction from natural-language meeting text.
- **Pydantic**: Validation of structured action-item data.
- **python-dotenv**: Loading local environment configuration.
- **pytest**: Automated testing.
- **Git**: Version control and development milestones.

## 6. Installation and Configuration

The following commands are intended for Windows PowerShell, from the project root.

### Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

If the repository includes a maintained `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
```

Otherwise, the main packages used by the application can be installed with:

```powershell
python -m pip install google-genai pydantic python-dotenv pytest
```

### Configure the Gemini API key

Create a `.env` file in the project root with:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

Do not commit the `.env` file or share your API key publicly.

## 7. Instructions for Using the Application

To process a transcript and display its extracted action items:

```powershell
python run.py sample_data/transcript_1.txt
```

To save the result to a JSON file:

```powershell
python run.py sample_data/transcript_1.txt --output outputs/result_1.json
```

The output directory is created if necessary. Providing the same output filename again replaces the existing file.

To display the command-line options:

```powershell
python run.py --help
```

## 8. Evaluation and Testing

The project includes an evaluator that compares extracted action items with expected examples. It checks the number of extracted tasks and compares task descriptions, owners, deadlines, and priorities. Task descriptions are matched using normalized text similarity with a threshold of **0.85** and one-to-one matching.

Automated tests were added using pytest. The current test suite contains **nine tests**:

- Empty transcript input.
- Whitespace-only transcript input.
- Missing Gemini API key.
- Invalid JSON returned by the model.
- Response data that fails Pydantic validation.
- Simulated Gemini API error.
- Missing transcript file in the CLI.
- Empty transcript file in the CLI.
- JSON export from the CLI.

All nine tests passed together during development. The tests use simulated responses where needed and do not require live Gemini requests.

Run the automated tests from the project root:

```powershell
$env:PYTHONPATH = "src"
python -m pytest -v
```

The extractor was also manually checked with a nonsensical transcript; for that example, Gemini returned an empty action-item list rather than inventing tasks. This is one observation, not a guarantee of performance on all inputs.

## 9. Limitations

The application depends on an external language model. Its results may vary depending on the wording of the transcript, model behavior, and API availability.

Important limitations include:

- Ambiguous task descriptions may lead to incorrect or incomplete extraction.
- Tasks mentioned without an explicitly assigned owner may be missed. During testing, the extractor failed to identify a task concerning dashboard documentation that was mentioned without anyone being assigned to it.
- Repeated references to the same task may be interpreted inconsistently.
- Deadlines expressed in relative terms are preserved as text rather than converted to calendar dates.
- A valid JSON structure does not guarantee that every extracted action item is factually correct.
- The evaluation dataset and automated tests cover selected scenarios, not every possible transcript.

## 10. Development and Future Plans

Development was organized into milestones covering API connectivity, structured extraction, Pydantic validation, evaluation, command-line operation, error handling, JSON export, and automated tests.

A possible future extension is to build a personal assistant that organizes extracted tasks by category and connects them to an external task-management service. This functionality is outside the current version of the extractor.

## 11. Development Approach

The project was developed with AI coding assistance, alongside manual implementation, testing, debugging, and review. The purpose of documenting the system is to make its behavior, technical decisions, and limitations understandable and reproducible.

Further details about architecture, evaluation methodology, and development decisions can be maintained in the `docs/` directory.
