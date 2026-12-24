# Meeting Action-Item Extractor
## Technical Decisions and Justification of the Proposed Solution

### 1. Introduction

The development of the Meeting Action-Item Extractor required selecting an approach for identifying actionable information from unstructured meeting transcripts. Unlike a structured form, a transcript may contain discussions, incomplete sentences, repeated references to the same responsibility, and deadlines expressed in different ways. The application therefore needs to interpret natural language while still producing data that can be processed reliably by other software components.

This document describes the main technical choices made during development, their purpose, and their advantages and limitations. The aim is not to present each selected technology as the only possible solution, but to explain why it was suitable for the scope of this project.

### 2. Choice of Programming Language

#### 2.1. Python

Python was selected as the main programming language for the application. The project requires text processing, integration with an external AI service, validation of structured data, and automated testing. Python allows these responsibilities to be implemented in separate modules while maintaining a relatively readable codebase.

The main reasons for using Python in this project are:

- Its straightforward syntax makes the processing sequence easier to follow and maintain.
- The standard library provides functionality for JSON processing, file operations, and command-line arguments.
- Existing packages support integration with Gemini, Pydantic validation, and automated testing.
- The language is suitable for developing an initial command-line prototype without introducing a web framework or additional infrastructure.

The project uses Python as an application and integration layer. The interpretation of the meeting transcript is performed by Gemini rather than by a custom machine-learning model written in Python.

### 3. Approach to Extracting Action Items

#### 3.1. Rule-Based Extraction and Language-Model Extraction

One possible approach would be to identify tasks through predefined keywords, regular expressions, or fixed sentence patterns. Such rules can be useful when the input follows a predictable format. However, meeting participants may assign work without using the same expressions every time. For example, a responsibility may be expressed as a direct instruction, a suggestion, or a statement about work that needs to be completed.

For this reason, the project uses a language model to interpret the transcript. The purpose of this choice is to handle variations in natural language without defining a separate rule for every possible sentence structure.

This approach also introduces limitations. The model may misunderstand a statement, omit an action item, or infer details that were not provided. Therefore, the model response is not treated as automatically correct simply because it is formatted as JSON.

#### 3.2. Gemini API and Google GenAI SDK

Gemini was chosen as the language model used for extracting action items. The Google GenAI SDK provides the connection between the Python application and the external model. The extractor prepares the prompt, sends the transcript through the SDK, and receives a response for further processing.

The model used during the documented implementation is configured in `extractor.py` as `gemini-3.5-flash-lite`. The model identifier is an implementation setting rather than a permanent architectural requirement; changing it would require compatibility and behavior checks.

**Advantages for the project:**

- Natural-language interpretation is available without training a model locally.
- The Python application can focus on input handling, validation, evaluation, and output.
- The extraction component is separated from the command-line interface.

**Disadvantages and limitations:**

- Extraction depends on an external API and its availability.
- Model output may vary between requests.
- API errors and usage constraints must be handled.
- A model response can be syntactically valid but factually incorrect.

No formal comparison of Gemini against other models was conducted as part of the documented version. The choice should therefore be understood as a practical implementation decision, not a claim that Gemini is the most accurate model for this task.

### 4. Prompt-Based Extraction

The extraction instructions are stored in `prompts.py`, separately from the code that sends the request. The prompt is formatted with the transcript before it is passed to Gemini.

This separation was chosen to make the extraction instructions easier to examine and modify. Changes to how tasks are described or how missing information should be represented do not require rewriting the command-line file handling or Pydantic models.

The intended behavior is to identify actual action items and preserve the available information about owners, priorities, and deadlines. Missing values should not be invented. For example, if a task is mentioned without an owner, the `owner` field should be `null` rather than a guessed name.

Prompt instructions are guidance to the model, not a guarantee. The evaluator and sample transcripts are used to check how well the model follows the intended behavior.

### 5. Structured JSON Output

The application uses JSON as the output format because it represents action items as named fields that can be read by other programs. The output contains an `action_items` list, with one object for each extracted task.

Each action item contains:

| Field | Purpose | Required value |
| --- | --- | --- |
| `task` | Describes the work to be completed. | A string |
| `owner` | Identifies the responsible person, when stated. | A string or `null` |
| `priority` | Records the stated priority, when available. | A string or `null` |
| `deadline` | Records the stated deadline, when available. | A string or `null` |

An example result is:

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

JSON was selected instead of an unstructured paragraph because it provides a consistent interface for printing, saving, evaluating, and potentially integrating the results with other applications.

### 6. Data Validation with Pydantic

#### 6.1. Purpose of Validation

Even when a model is instructed to return JSON, its response may be malformed or may contain fields that do not match the expected structure. For this reason, the application performs two separate checks:

1. `json.loads()` checks whether the response text can be parsed as JSON.
2. `MeetingActionItems.model_validate()` checks whether the parsed data matches the Pydantic models.

The first step concerns JSON syntax. The second concerns the expected structure and field types.

#### 6.2. Why Pydantic Was Selected

Pydantic was selected because the project needs a clear definition of valid output data. The `ActionItem` model requires `task`, while `owner`, `priority`, and `deadline` can be missing and are represented by `None` in Python.

The `MeetingActionItems` model contains the list of extracted items. This allows the extractor to return a validated object instead of passing an unchecked dictionary directly to the CLI.

The main advantages are:

- The expected data structure is defined in one place.
- Missing required fields can be detected.
- Incorrect field types can be reported through validation errors.
- The validated result can be serialized to formatted JSON for display or export.

Pydantic does **not** verify whether the task description or deadline agrees with the original transcript. This distinction is important: **structural validation and extraction accuracy are separate concerns**.

### 7. Evaluation of Extraction Results

The project includes an evaluation module that compares extracted action items with expected results prepared for sample cases. This was added because successful JSON parsing and schema validation do not establish whether the model identified the correct tasks.

#### 7.1. Task Matching

The evaluator uses normalized task descriptions and text similarity to compare expected and extracted items. The selected similarity threshold is **0.85**.

An exact string comparison would reject some descriptions that refer to the same work but use slightly different wording. Similarity matching provides more flexibility. However, a similarity score does not fully capture meaning, and different tasks may sometimes contain similar words.

#### 7.2. One-to-One Matching

A greedy one-to-one matching approach was selected so that an extracted item cannot be counted as the match for multiple expected tasks. This makes the comparison less dependent on the order in which action items appear.

The evaluator also checks task counts and compares the owner, deadline, and priority fields after matching. These checks help identify omitted tasks and incorrect details.

**Limitations of the chosen approach:**

- Greedy matching does not guarantee the best possible assignment across every combination of tasks.
- A fixed similarity threshold may behave differently with short and long descriptions.
- Text similarity cannot by itself establish factual or semantic equivalence.
- Results depend on the quality and variety of the expected examples.

The threshold and matching method are documented choices for this version and can be revisited if the evaluation dataset is expanded.

### 8. Command-Line Interface

A command-line interface was selected for the first version rather than a graphical or web-based interface. The purpose of the project is to demonstrate the extraction pipeline and its reliability, so a CLI provides a direct way to supply input and inspect output without requiring a frontend or server.

Python's `argparse` library is used to receive the transcript file path and the optional `--output` argument.

**Display the result:**

```powershell
python run.py sample_data/transcript_1.txt
```

**Save the result:**

```powershell
python run.py sample_data/transcript_1.txt --output outputs/result_1.json
```

The optional export functionality was added so that results can be reused outside the terminal. The output directory is created when necessary. In the current implementation, writing to an existing output filename replaces the previous file.

The CLI is responsible for presenting errors in a readable form. The extraction module remains responsible for producing validated data or raising exceptions when a processing step fails.

### 9. Error-Handling Decisions

Error handling was introduced to distinguish failures caused by the input, the external API, the model response, and file operations.

| Error category | Handling approach |
| --- | --- |
| Missing transcript file | The CLI catches `FileNotFoundError` and reports the file path. |
| Empty or whitespace-only transcript | The extractor raises `ValueError`. |
| Missing API key | The extractor raises `ValueError` before contacting Gemini. |
| Gemini API failure | The API exception is propagated and presented by the CLI. |
| Malformed JSON | `JSONDecodeError` identifies a parsing failure. |
| Invalid response structure | Pydantic raises `ValidationError`. |
| Failure to save output | The CLI catches `OSError` and reports the write failure. |

This design separates error detection from user-facing presentation. It also avoids hiding errors behind a generic message, making failures easier to understand during testing and debugging.

A 503 API failure was observed during manual testing. The application reported the service error rather than terminating with an unhandled traceback. Automatic retries were not part of the documented CLI milestone.

### 10. Automated Testing with pytest

The project uses `pytest` for automated tests. It was selected as a practical way to verify expected Python behavior through small, independently executable test functions.

The tests cover input validation, missing configuration, malformed model responses, schema validation failures, a simulated API error, missing or empty transcript files, and JSON export.

For tests involving Gemini responses, fake clients and mock results are used instead of real network calls. This makes the tests repeatable and allows specific failure conditions to be reproduced without depending on API availability.

The complete suite contained **nine tests**, all of which passed in the documented run. These tests cover selected behaviors and should not be interpreted as proof that every possible transcript or failure condition has been tested.

### 11. Configuration and Project Organization

The API key is read from the `GEMINI_API_KEY` environment variable, with `python-dotenv` used to load local configuration from `.env`. Keeping the key outside the source code avoids placing credentials directly in the project files. The `.env` file should not be committed to version control.

The project uses a `src/meeting_extractor/` package for the extraction, prompt, schema, and evaluation modules. The root `run.py` acts as the command-line entry point, while the `tests/` directory contains automated checks.

This organization was chosen to separate the responsibilities of the application and make individual parts easier to review, test, and modify.

### 12. Development Process and AI Assistance

Development was carried out incrementally, with features implemented and tested in separate milestones. The main milestones included connecting to Gemini, returning structured JSON, introducing Pydantic validation, adding evaluation logic, implementing the CLI, improving error handling, supporting JSON export, and writing automated tests.

AI coding assistance was used to suggest implementations and help troubleshoot errors. The resulting code was integrated, executed, and checked through manual tests and automated test cases. This documentation describes the actual design and behavior of the project rather than presenting the implementation as entirely independent work.

### 13. Conclusions and Possible Improvements

The selected technologies provide a relatively simple architecture for extracting structured information from meeting transcripts. Gemini performs natural-language interpretation, Python coordinates processing, Pydantic validates the data structure, and pytest verifies selected software behaviors. The evaluator adds a separate mechanism for examining extraction quality.

The main trade-off is that a language model provides flexibility when interpreting natural language but cannot guarantee accurate extraction in every case. The system therefore requires evaluation, validation, and clear reporting of limitations.

Possible future improvements include expanding the evaluation cases, refining task matching, improving handling of repeated tasks and ambiguous deadlines, and integrating extracted action items with a personal task-management assistant. These are future directions rather than features claimed to be present in the current version.
