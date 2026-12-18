from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from ipl_chat import (
    IPLChatError,
    IPLChatbot,
    build_prompt,
    friendly_error_message,
    get_dataset_overview,
)

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_DIR / "data" / "ipl_matches.csv"


class FakeFiles:
    def __init__(self):
        self.calls = []

    def upload(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(name="files/test-ipl-csv", state="ACTIVE")


class FakeModels:
    def __init__(self, response_text="The answer is based on the supplied dataset."):
        self.calls = []
        self.response_text = response_text

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(text=self.response_text)


class FakeClient:
    def __init__(self, response_text="The answer is based on the supplied dataset."):
        self.files = FakeFiles()
        self.models = FakeModels(response_text=response_text)


def test_real_dataset_overview():
    overview = get_dataset_overview(DATA_PATH)
    assert overview["row_count"] == 1243
    assert overview["column_count"] == 20
    assert overview["season_start"] == 2008
    assert overview["season_end"] == 2026
    assert overview["team_count"] == 15


def test_missing_dataset_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        get_dataset_overview(tmp_path / "missing.csv")


def test_prompt_requires_a_question():
    with pytest.raises(ValueError, match="enter a question"):
        build_prompt("   ")


def test_prompt_contains_question_and_history():
    prompt = build_prompt(
        "Which team won in 2023?",
        [{"role": "user", "content": "Tell me about the 2023 season."}],
    )
    assert "Which team won in 2023?" in prompt
    assert "Tell me about the 2023 season." in prompt
    assert "Use only the attached IPL CSV" in prompt


def test_prompt_rejects_very_long_question():
    with pytest.raises(ValueError, match="1,000 characters"):
        build_prompt("x" * 1001)


def test_chatbot_uploads_csv_and_returns_answer():
    client = FakeClient("Gujarat Titans recorded the most wins in the supplied 2023 data.")
    bot = IPLChatbot(data_path=DATA_PATH, model="fake-model", api_key="test-key", client=client)
    answer = bot.ask("Which team won the most matches in 2023?")

    assert "Gujarat Titans" in answer
    assert len(client.files.calls) == 1
    assert client.files.calls[0]["file"] == str(DATA_PATH)
    assert client.files.calls[0]["config"]["mime_type"] == "text/csv"
    assert len(client.models.calls) == 1
    request = client.models.calls[0]
    assert request["model"] == "fake-model"
    assert len(request["contents"]) == 2
    assert "Which team won the most matches in 2023?" in request["contents"][0]


def test_chatbot_reuses_uploaded_dataset_for_multiple_questions():
    client = FakeClient()
    bot = IPLChatbot(data_path=DATA_PATH, api_key="test-key", client=client)
    bot.ask("How many records are there?")
    bot.ask("Which seasons are included?")
    assert len(client.files.calls) == 1
    assert len(client.models.calls) == 2


def test_chatbot_includes_recent_history():
    client = FakeClient()
    bot = IPLChatbot(data_path=DATA_PATH, api_key="test-key", client=client)
    bot.ask(
        "What about the runner-up?",
        history=[{"role": "user", "content": "Who won the 2023 season?"}],
    )
    prompt = client.models.calls[0]["contents"][0]
    assert "Who won the 2023 season?" in prompt
    assert "What about the runner-up?" in prompt


def test_missing_api_key_is_reported():
    bot = IPLChatbot(data_path=DATA_PATH, api_key=None, client=None)
    bot.api_key = None
    with pytest.raises(IPLChatError, match="API key not found"):
        bot._get_client()


def test_empty_gemini_response_is_reported():
    client = FakeClient("   ")
    bot = IPLChatbot(data_path=DATA_PATH, api_key="test-key", client=client)
    with pytest.raises(IPLChatError, match="no visible answer"):
        bot.ask("Tell me about the dataset.")


def test_generation_config_uses_low_thinking_and_larger_output_limit():
    client = FakeClient("A short answer.")
    bot = IPLChatbot(data_path=DATA_PATH, api_key="test-key", client=client)
    bot.ask("How many matches are in the dataset?")

    config = client.models.calls[0]["config"]
    if isinstance(config, dict):
        assert config["max_output_tokens"] == 8192
        assert config["thinking_config"]["thinking_level"] == "LOW"
    else:
        assert config.max_output_tokens == 8192
        assert config.thinking_config.thinking_level == "LOW"


def test_max_tokens_empty_response_has_actionable_diagnostic():
    client = FakeClient("")
    client.models.generate_content = lambda **kwargs: SimpleNamespace(
        text="",
        candidates=[
            SimpleNamespace(
                finish_reason=SimpleNamespace(name="MAX_TOKENS"),
                content=SimpleNamespace(parts=None),
            )
        ],
        usage_metadata=SimpleNamespace(
            thoughts_token_count=1400,
            candidates_token_count=0,
        ),
    )
    bot = IPLChatbot(data_path=DATA_PATH, api_key="test-key", client=client)

    with pytest.raises(IPLChatError, match="finish_reason=MAX_TOKENS"):
        bot.ask("Which team won the most matches in 2023?")


@pytest.mark.parametrize(
    ("raw_error", "expected"),
    [
        (RuntimeError("HTTP 503 Service Unavailable"), "temporarily unavailable (503)"),
        (RuntimeError("429 RESOURCE_EXHAUSTED quota exceeded"), "usage limit reached (429)"),
        (RuntimeError("403 permission denied"), "could not access the API"),
        (RuntimeError("404 model not found"), "could not find the selected model"),
    ],
)
def test_friendly_error_messages(raw_error, expected):
    assert expected in friendly_error_message(raw_error)


def test_upload_failure_is_wrapped_in_friendly_error():
    class BrokenFiles:
        def upload(self, **kwargs):
            raise RuntimeError("HTTP 503 Service Unavailable")

    client = SimpleNamespace(files=BrokenFiles(), models=FakeModels())
    bot = IPLChatbot(data_path=DATA_PATH, api_key="test-key", client=client)
    with pytest.raises(IPLChatError, match="temporarily unavailable"):
        bot.ask("How many matches are in the file?")
