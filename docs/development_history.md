# Meeting Action-Item Extractor
## Development History, Implemented Features, and Future Plans

### 1. Introduction

The Meeting Action-Item Extractor was developed as a Python application for identifying tasks, responsible persons, priorities, and deadlines from meeting transcripts. The main objective was to convert information written in natural language into a consistent JSON structure that can be reviewed, evaluated, and reused by other applications.

The development process was organized into separate milestones. Each stage introduced a new responsibility to the system, followed by manual verification or automated tests. This approach made it possible to identify problems in individual components before adding more functionality.

This document describes the progression of the project, the main technical changes, problems encountered during development, and possible directions for future work. It records implemented features separately from planned improvements.

### 2. Initial Project Objectives

At the beginning of development, the application was intended to:

- Accept meeting notes or transcript text as input.
- Identify actionable tasks using an AI model.
- Extract the owner, deadline, and priority when those details are stated.
- Represent missing information with `null` instead of inventing values.
- Return information in a structured JSON format.
- Validate the structure of the extracted data.
- Compare extracted results with expected examples.
- Provide a practical command-line interface and a way to save results.

The scope was deliberately kept small enough to implement and explain as a complete portfolio project. Features such as a graphical interface, database, and task-management integration were not required for the initial version.

### 3. Development Milestones

#### 3.1. Establishing the Python Project and Gemini Connection

The first stage involved preparing the project structure and connecting the Python application to Gemini through the Google GenAI SDK. The API key was stored in local environment configuration and read by the application rather than being placed directly in the source code.

A basic API connection test was used to confirm that the application could communicate with the model. This established the foundation for extracting information from transcript text.

**Recorded Git milestone:**

```text
7e87a99 feat: verify LLM API connection
```

#### 3.2. Structured Action-Item Extraction

After verifying the API connection, the extraction logic was developed. A prompt was prepared to instruct Gemini to identify tasks and return the information as structured JSON.

The output was organized around four fields: `task`, `owner`, `priority`, and `deadline`. The `action_items` list was used to contain multiple tasks from a single meeting. Missing details were intended to remain `null` rather than being filled with assumptions.

This stage changed the project from a simple API connection test into an application capable of processing meeting text and returning actionable information.

**Recorded Git milestone:**

```text
5eb6bd5 feat: extract action items as structured JSON
```

#### 3.3. Validation with Pydantic

The next stage introduced Pydantic models to verify the structure of the information returned by Gemini.

The `ActionItem` model defines a required `task` field and optional `owner`, `priority`, and `deadline` fields. The `MeetingActionItems` model contains a list of action items.

The model response is first parsed as JSON and then checked against these schemas. This provides a clear distinction between a response that contains valid JSON syntax and one that contains the required information in the expected structure.

Pydantic validation does not verify whether the extracted information is factually correct. For this reason, a separate evaluation stage was developed later.

**Recorded Git milestone:**

```text
6dc09d4 feat: validate extraction results with Pydantic
```

#### 3.4. Evaluation of Extraction Results

Once structured output validation was working, the next objective was to examine whether the extracted tasks matched the expected information in sample transcripts.

An evaluation module was introduced to compare the number of extracted tasks and their owners with predefined expected results. The evaluation logic was subsequently extended to compare task descriptions, deadlines, and priorities.

The task comparison uses normalized text similarity with a threshold of **0.85**. A greedy one-to-one matching approach was selected so that an extracted task cannot be matched repeatedly to different expected tasks. The evaluator also compares owners, deadlines, and priorities after matching.

The latest recorded evaluation results for two prepared cases reported three of three tasks, owners, deadlines, and priorities correctly matched in each case under the evaluator's rules.

These results describe the prepared examples and should not be interpreted as a general accuracy measurement for Gemini.

**Recorded Git milestone for the earlier evaluation stage:**

```text
bf50ace feat: add extraction evaluation with owner accuracy
```

Further improvements to matching and field comparisons were discussed and implemented during development. Their individual commit identifiers are not recorded here because they have not been independently verified from the available Git history.

#### 3.5. Command-Line Interface

The application was then extended with `run.py`, which provides a command-line interface using Python's `argparse` library.

The CLI accepts the path to a transcript text file, reads the content, and calls the extraction function. If extraction succeeds, the validated result is displayed as formatted JSON.

This stage made the application easier to use without requiring modifications to the source code for every new transcript.

#### 3.6. Error Handling and JSON Export

During manual testing, several failure conditions were examined, including missing transcript files, empty text, invalid API configuration, and errors returned by Gemini.

A real API failure with code **503** and status **UNAVAILABLE** was observed. The command-line interface was updated to present a readable error instead of leaving the user with an unhandled traceback. Separate handlers were also added for malformed JSON, Pydantic validation errors, and file-writing errors.

One problem encountered during refactoring was that the CLI completed execution without printing the result. The extraction function still returned data, but the output statement in `run.py` had been removed. Restoring the print operation resolved the issue and reinforced the separation between returning a value from a function and displaying that value to the user.

The optional `--output` argument was then added. When an output path is provided, the application creates the destination directory if necessary and saves the validated result as formatted JSON. When the option is omitted, the original terminal output behavior remains available.

**Recorded Git milestone:**

```text
b425dc8 feat: add CLI with JSON export and error handling
```

#### 3.7. Automated Testing

After the CLI and error handling were implemented, automated tests were added using `pytest`.

The extractor tests cover empty transcripts, whitespace-only transcripts, missing API keys, malformed JSON, invalid Pydantic data, and simulated Gemini API failures. The CLI tests cover missing transcript files, empty transcript files, and JSON export.

Fake Gemini responses and temporary files were used to make the tests repeatable without contacting the live API. The complete suite contained **nine tests** and all nine passed in the recorded run.

```text
9 passed in 10.18s
```

This result confirms the selected behaviors at the time of testing. It does not establish that all possible errors or transcript variations have been covered.

**Recorded Git milestone:**

```text
ff7e53f test: add automated extractor and CLI tests
```

### 4. Problems Identified During Development

The development process included several issues that required investigation and correction.

#### 4.1. Module Imports and Project Structure

The application uses a `src/` directory for its Python package. During development, some commands did not locate the package unless the source directory was available on Python's import path.

The CLI explicitly adds the source directory to the Python path, and automated tests were run from the project root with `PYTHONPATH` set to `src`.

This highlighted the importance of understanding how Python resolves modules in a project that separates source code from the root command-line entry point.

#### 4.2. Error Presentation

An early approach printed diagnostic information inside the extractor and then displayed an additional error message in the CLI. This caused the same failure to be reported twice.

The implementation was simplified so that the extractor propagates the relevant exception and the CLI handles user-facing error presentation. This keeps the responsibilities of the modules more clearly separated.

#### 4.3. Output After Refactoring

After changes to error handling, the CLI executed without displaying the extracted result. The cause was a missing print statement in `run.py`, not a failure of Gemini or Pydantic.

The issue was resolved by restoring the output statement after the exception handlers. It demonstrated the importance of retesting successful behavior after modifying error-handling code.

#### 4.4. External API Availability

The application encountered a genuine Gemini service error during testing. This was not caused by malformed input or an invalid schema. The CLI was able to report the API error, and a separate automated test was later created to simulate this situation reliably.

The current implementation reports such failures; an automatic retry strategy was not part of the documented milestone.

### 5. Additional Manual Evaluation

In addition to the automated tests, a transcript containing nonsensical statements was used to observe whether Gemini would invent action items when none were present.

The application returned:

```json
{
  "action_items": []
}
```

This was the expected result for that particular example. However, one successful case does not guarantee that the model will always reject irrelevant information or avoid invented tasks.

Other useful evaluation scenarios were identified during development, including repeated tasks, additional details mentioned later in a meeting, tasks appearing near the end of a transcript, and ambiguous deadlines. These remain possible additions to the evaluation dataset rather than completed automated tests.

### 6. Current Implemented Functionality

At the end of the recorded development milestones, the application includes:

- Gemini-based extraction of action items from transcript text.
- Structured JSON containing tasks, owners, priorities, and deadlines.
- Pydantic validation of the extracted data.
- An evaluator for comparing results with expected examples.
- A command-line interface for processing transcript files.
- Error handling for several input, API, parsing, validation, and output conditions.
- Optional export of results to JSON files.
- Nine automated tests covering selected extractor and CLI behaviors.

The current version is a command-line application. It does not include a graphical interface, persistent task database, or external task-management synchronization.

### 7. Future Plans and Development

The following improvements may be considered after the initial version has been reviewed and documented:

1. **Additional evaluation examples:** Expand the dataset with longer transcripts, repeated tasks, and ambiguous assignments.
2. **Improved task matching:** Review the limitations of greedy text-similarity matching and consider more robust comparisons where necessary.
3. **Deadline processing:** Investigate ways to handle relative or ambiguous deadlines without introducing unsupported dates.
4. **Extended automated testing:** Add CLI tests for malformed model output, schema failures, and output-writing errors.
5. **Personal assistant integration:** Use the extractor as the foundation of a system that organizes tasks into categories and may connect to an external task-management service.

These features are possible future developments, not functionality claimed to be present in the documented version.

### 8. Development Approach and Use of AI Assistance

The project was developed incrementally with AI coding assistance. Suggestions for implementation and debugging were reviewed through practical changes, manual execution, and automated tests. The development process also involved selecting the project scope, deciding which behaviors needed evaluation, examining errors, and organizing Git milestones.

The purpose of documenting this process is to provide an accurate description of the implemented system and its development history. The project should be evaluated on its functionality, testing, and the ability to explain its design rather than on an assumption that every line of code was written without assistance.

### 9. Conclusions

The Meeting Action-Item Extractor progressed from a basic Gemini API connection into a Python application capable of processing meeting transcripts, validating structured results, evaluating extraction quality, and exporting JSON through a command-line interface.

The use of separate development milestones made it possible to add functionality gradually and verify the system after important changes. Automated tests provide a repeatable way to check selected software behaviors, while the evaluator provides a separate method for examining extraction quality.

The project now has a documented foundation for further improvement. Its current limitations, particularly those related to language-model interpretation and the size of the evaluation dataset, remain important considerations for future development.
