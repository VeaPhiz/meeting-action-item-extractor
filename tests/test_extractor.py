import pytest

from meeting_extractor.extractor import extract_action_items

import json
from types import SimpleNamespace
from google import genai
from pydantic import ValidationError

from unittest.mock import Mock
from google.genai import errors

def test_empty_transcript():
    with pytest.raises(
        ValueError,
        match="Transcript cannot be empty"
    ):
        extract_action_items("")

def test_whitespace_transcript():
    with pytest.raises(
        ValueError,
        match="Transcript cannot be empty"
    ):
        extract_action_items("   ")

def test_missing_api_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")

    with pytest.raises(
        ValueError,
        match="GEMINI_API_KEY is missing"
    ):
        extract_action_items("John will prepare the budget report.")

def test_invalid_json_response(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    fake_response = SimpleNamespace(
        text='{"action_items": ['
    )

    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: fake_response
        )
    )

    monkeypatch.setattr(
        genai,
        "Client",
        lambda **kwargs: fake_client
    )

    with pytest.raises(json.JSONDecodeError):
        extract_action_items("John will prepare the budget report.")

def test_invalid_schema_response(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    fake_response = SimpleNamespace(
        text='{"action_items": [{"owner": "John"}]}'
    )

    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: fake_response
        )
    )

    monkeypatch.setattr(
        genai,
        "Client",
        lambda **kwargs: fake_client
    )

    with pytest.raises(ValidationError):
        extract_action_items("John will prepare the budget report.")

def test_gemini_api_error(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    fake_error = errors.ServerError(
        503,
        {
            "error": {
                "code": 503,
                "message": "Model temporarily unavailable",
                "status": "UNAVAILABLE"
            }
        }
    )

    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=Mock(side_effect=fake_error)
        )
    )

    monkeypatch.setattr(
        genai,
        "Client",
        lambda **kwargs: fake_client
    )

    with pytest.raises(errors.APIError) as exc_info:
        extract_action_items("John will prepare the budget report.")

    assert exc_info.value.code == 503
    assert exc_info.value.message == "Model temporarily unavailable"