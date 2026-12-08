import json
import os
import sys
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import Any

from jsonschema import validate, ValidationError


# The schema is the contract every model response must follow.
SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "age": {"type": "integer", "minimum": 1, "maximum": 120},
        "course": {"type": "string", "minLength": 1},
        "is_student": {"type": "boolean"}
    },
    "required": ["name", "age", "course", "is_student"],
    "additionalProperties": False
}


@dataclass
class Student:
    name: str
    age: int
    course: str
    is_student: bool


def call_ai(prompt: str) -> str:
    """Call an OpenAI-compatible Chat Completions API."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Set your API key before running the project."
        )

    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    payload = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "Return only one valid JSON object. Follow the requested fields "
                    "and data types exactly. Do not include Markdown or explanations."
                )
            },
            {"role": "user", "content": prompt}
        ]
    }

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"AI API returned HTTP {error.code}: {details}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"Could not connect to AI API: {error}") from error

    return result["choices"][0]["message"]["content"]


def get_valid_student(max_retries: int = 3) -> Student:
    """Generate, parse and validate output; retry when parsing/schema checks fail."""
    prompt = (
        "Create sample student information. Return a JSON object with exactly "
        "these fields: name (string), age (integer from 1 to 120), "
        "course (string), is_student (boolean)."
    )
    last_error = "No response received."

    for attempt in range(1, max_retries + 1):
        try:
            raw_output = call_ai(prompt)
            data: Any = json.loads(raw_output)
            validate(instance=data, schema=SCHEMA)

            # Convert validated dictionary into a typed Python object.
            return Student(**data)

        except (json.JSONDecodeError, ValidationError, TypeError, KeyError) as error:
            last_error = str(error)
            prompt = (
                "Your previous response was invalid. Correct it and return only "
                "a JSON object with name (string), age (integer from 1 to 120), "
                "course (string), and is_student (boolean). "
                f"Validation error: {last_error}"
            )
            print(f"Attempt {attempt}/{max_retries} failed validation: {last_error}")
        except RuntimeError:
            # Configuration/network/API errors should be shown, not retried as bad JSON.
            raise

    raise RuntimeError(
        f"Could not get valid JSON after {max_retries} attempts. Last error: {last_error}"
    )


def main() -> None:
    try:
        student = get_valid_student(max_retries=3)
        print("\nValid JSON generated and validated:")
        print(json.dumps(student.__dict__, indent=4))
        print("\nPython data type:", type(student).__name__)
    except Exception as error:
        print(f"\nProject error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
