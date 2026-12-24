# Meeting Action-Item Extractor
## System Architecture and Description of the Proposed Solution

### 1. Introduction

The Meeting Action-Item Extractor is a Python application designed to identify and organize tasks mentioned in meeting transcripts. During meetings, responsibilities and deadlines may be expressed in different ways and may appear alongside discussions that do not contain actionable information. The objective of the application is to process this unstructured text and present the relevant information in a consistent format.

The proposed solution combines a language model for interpreting the transcript with conventional Python components for input processing, data validation, evaluation, and command-line operation. The responsibilities of these components are separated so that the extraction process can be tested and modified without requiring changes to the entire application.

### 2. General Architecture of the System

The application follows a sequential processing approach. A user supplies a text file through the command-line interface. The file content is checked and passed to the extraction module, which prepares a request for the Gemini API. The response is parsed as JSON and validated using Pydantic models. After successful validation, the results can be displayed in the terminal or saved to a JSON file.

The main stages are:

1. **Input:** A transcript file is provided to `run.py`.
2. **File processing:** The command-line interface reads the file as UTF-8 text and reports a missing-file error when necessary.
3. **Input validation:** `extractor.py` rejects empty or whitespace-only text and checks that the Gemini API key is available.
4. **Prompt preparation:** The transcript is inserted into the extraction prompt defined in `prompts.py`.
5. **AI extraction:** The Google GenAI client sends the prompt to Gemini and receives a response.
6. **JSON parsing:** The returned text is converted into a Python data structure.
7. **Schema validation:** Pydantic checks whether the data matches the expected action-item structure.
8. **Output:** The CLI prints the validated JSON or saves it at the path specified by `--output`.

This division allows the application to distinguish between file errors, invalid input, API failures, malformed JSON, and data that does not match the required schema.

### 3. Organization of the Project

The following files have separate roles within the application:

| File or directory | Responsibility |
| --- | --- |
| `run.py` | Command-line arguments, transcript loading, user-facing errors, and JSON export. |
| `src/meeting_extractor/extractor.py` | Transcript validation, Gemini request, JSON parsing, and schema validation. |
| `src/meeting_extractor/prompts.py` | Instructions supplied to Gemini for extracting action items. |
| `src/meeting_extractor/schemas.py` | Pydantic models describing the required output structure. |
| `src/meeting_extractor/evaluator.py` | Comparison of extracted results with expected examples. |
| `tests/test_extractor.py` | Automated tests for input, API, parsing, and schema failures. |
| `tests/test_cli.py` | Automated tests for command-line file handling and JSON export. |
| `sample_data/` | Sample transcripts used during development and manual evaluation. |
| `docs/` | Detailed explanations of the design, evaluation, and development process. |

The `src/meeting_extractor/` directory contains the application logic, while `run.py` provides the interface through which users execute it.

### 4. Description of the Software Modules

#### 4.1. Command-Line Module (`run.py`)

The command-line module is responsible for interaction between the user and the application. It uses Python's `argparse` library to receive the path of the transcript file and an optional output path.

The transcript path is required. The `--output` argument is optional. If the argument is omitted, the result is displayed in the terminal. If an output path is provided, the application creates any missing parent directories and writes the formatted JSON to that file. Using the same filename again replaces the previous content.

This module also converts expected failures into understandable command-line messages. For example, it handles missing files, invalid transcript input, Gemini API errors, JSON parsing failures, Pydantic validation failures, and errors encountered while writing an output file.

#### 4.2. Extraction Module (`extractor.py`)

The extraction module contains the main processing function, `extract_action_items(transcript)`. Its purpose is to accept transcript text and return validated action items.

The function first checks that the supplied value is a non-empty string. It then loads the environment configuration and retrieves `GEMINI_API_KEY`. If the key is missing or contains only whitespace, extraction stops with an input configuration error.

When the input is valid, the function creates a Gemini client, formats the extraction prompt with the transcript, and calls the model through the Google GenAI SDK. The response text is parsed with `json.loads()` and passed to `MeetingActionItems.model_validate()`.

The function returns the validated Pydantic result. It does not decide how the result should be displayed or where it should be stored. Those responsibilities remain with the command-line module.

#### 4.3. Prompt Module (`prompts.py`)

The prompt module stores the instructions used for extraction. Separating the prompt from the main extraction logic makes it easier to review or revise the model's instructions without changing the surrounding Python operations.

The prompt's purpose is to guide Gemini toward identifying actionable tasks and returning structured information about their owners, priorities, and deadlines. Information that is not stated in the transcript should not be invented. The effectiveness of these instructions is assessed through extraction evaluation rather than assumed from the format of the response alone.

#### 4.4. Data Models (`schemas.py`)

The application uses two Pydantic models:

- **`ActionItem`** represents one extracted task. The `task` field is required. The `owner`, `priority`, and `deadline` fields are optional and default to `None`.
- **`MeetingActionItems`** contains an `action_items` list of `ActionItem` objects.

An example of the expected structure is:

```json
{
  "action_items": [
    {
      "owner": "John",
      "task": "Prepare the budget report",
      "priority": null,
      "deadline": "Friday"
    }
  ]
}
```

Pydantic validation checks the structure and types of the extracted data. It can detect missing required fields, such as `task`, but it cannot independently determine whether a task was correctly understood from the original meeting.

#### 4.5. Evaluation Module (`evaluator.py`)

The evaluation module compares the extracted action items with expected results prepared for sample transcripts. It is separate from the main CLI extraction flow and is used to assess extraction quality during development.

The evaluator compares the number of tasks and examines task descriptions, owners, deadlines, and priorities. Task descriptions are normalized and compared using text similarity, with a similarity threshold of **0.85**. A greedy one-to-one matching approach prevents the same extracted task from being matched repeatedly to multiple expected tasks.

The owner, deadline, and priority comparisons provide additional information about the correctness of matched items. These checks are useful for identifying omissions and incorrect assignments, although similarity-based matching does not guarantee that two differently worded tasks have exactly the same meaning.

### 5. Error Handling

The application distinguishes several types of errors according to where they occur:

| Situation | Expected behavior |
| --- | --- |
| Transcript file does not exist | The CLI reports that the file was not found. |
| Transcript is empty or contains only whitespace | The extractor raises `ValueError`. |
| Gemini API key is missing | The extractor raises `ValueError` with a configuration message. |
| Gemini request fails | The API exception propagates to the CLI for a readable error message. |
| Gemini returns malformed JSON | JSON parsing raises `JSONDecodeError`. |
| Parsed JSON does not match the schema | Pydantic raises `ValidationError`. |
| JSON output cannot be written | The CLI reports a file-writing error. |

This approach separates error detection from presentation. The extraction module raises relevant exceptions, while the command-line module explains them to the user.

### 6. Testing of the Architecture

Automated tests were created with `pytest` to verify the behavior of individual components without repeatedly contacting Gemini.

The extractor tests cover empty input, whitespace-only input, a missing API key, invalid JSON, schema validation failure, and a simulated Gemini API error. The CLI tests cover missing transcript files, empty transcript files, and JSON export.

The full test suite contained **nine passing tests** during the development review. Mock objects and temporary files were used where appropriate so that failures could be reproduced in a controlled environment.

The tests verify selected software behaviors. They do not establish that the language model will always identify every action item correctly. Model interpretation is assessed separately using sample transcripts and the evaluation module.

### 7. Design Considerations and Limitations

The architecture is intentionally limited to a small command-line application. It does not require a database or a web interface for its current purpose. Structured JSON output makes it possible to reuse the extracted information in other systems later.

The separation between the extraction module, schemas, evaluator, and CLI supports maintenance and future development. For example, the output format can be checked independently of the model response, and the evaluator can be extended with additional cases without changing the command-line interface.

There are also limitations:

- Extraction depends on the availability and behavior of an external AI model.
- A valid schema does not guarantee factual accuracy.
- Ambiguous or repeated task descriptions may lead to incorrect extraction.
- Relative deadlines remain textual descriptions rather than normalized calendar dates.
- The current automated tests cover selected paths rather than every possible error or transcript.

### 8. Conclusions and Future Development

The proposed architecture combines AI-based interpretation with conventional software validation and testing. Each module performs a specific responsibility, from loading a transcript to producing structured and validated output. This organization makes the system easier to explain, test, and extend.

A possible future development is to use the extractor as the foundation of a personal assistant that organizes tasks into categories and transfers them to an external task-management service. Such integration is outside the current version and would require additional components for storage, synchronization, and user interaction.
