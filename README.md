# Structured Output – UpStartInterns Task 02

## Project overview
This project asks an AI model to return student information as JSON. Python then parses the response, checks it against a JSON Schema, and retries if the response is invalid.

## Requirements
- Python 3.10 or newer
- An API key for an OpenAI-compatible Chat Completions service

## Files
- `main.py` – calls the AI model, parses JSON, validates the schema, retries invalid output, and converts valid data into a Python dataclass.
- `requirements.txt` – required Python package.

## Setup

1. Install Python.
2. Open a terminal in this project folder.
3. Install the dependency:

   ```bash
   pip install -r requirements.txt
   ```

4. Set your API key as an environment variable. Do not paste your key into the code or upload it to GitHub.

   **Windows PowerShell**
   ```powershell
   $env:OPENAI_API_KEY="your-api-key"
   ```

   **macOS / Linux**
   ```bash
   export OPENAI_API_KEY="your-api-key"
   ```

5. Run the program:

   ```bash
   python main.py
   ```

## Optional configuration
The defaults are the OpenAI API and `gpt-4o-mini`. To use another compatible service/model, set:

- `OPENAI_BASE_URL` – API base URL, default: `https://api.openai.com/v1`
- `OPENAI_MODEL` – model name, default: `gpt-4o-mini`

## What the program checks
The schema requires:
- `name`: non-empty string
- `age`: integer from 1 to 120
- `course`: non-empty string
- `is_student`: boolean

Extra fields are rejected. Missing fields and incorrect types are rejected too.

## Retry and reliability
The program makes up to three attempts. If JSON parsing or schema validation fails, it sends the error back to the model and asks it to correct the response. If all attempts fail, the program stops with a clear error.

A retry limit cannot guarantee that an external AI service will always return valid data. Instead, this program guarantees that it only returns a `Student` object after successful parsing and schema validation; otherwise it reports failure.

## Expected output
The exact student values can vary. A successful run looks like:

```text
Valid JSON generated and validated:
{
    "name": "Robin",
    "age": 21,
    "course": "Data Science",
    "is_student": true
}

Python data type: Student
```

## Concepts learned
- JSON and JSON Schema
- Parsing JSON in Python
- Validating data types and required fields
- Retrying after invalid model output
- Using a dataclass for typed Python data

## GitHub submission
Create a **public** GitHub repository named `structured-output-task-02`, then upload `main.py`, `requirements.txt`, and `README.md`. Do not upload API keys. Submit the repository URL to UpStartInterns.
Testing Results

The project was tested using sample JSON responses.

- The first response contained an incorrect data type.
- The validation system rejected the incorrect response.
- The retry mechanism tried again.
- The second response passed JSON Schema validation.

Result: The validation and retry mechanism worked successfully in the test.

Note: Actual AI API integration requires a valid API key and has not yet been tested.
