from __future__ import annotations

import csv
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


class FakeFiles:
    def __init__(self):
        self.calls = []

    def upload(self, file, config):
        uploaded = SimpleNamespace(
            uri="fake://ipl-matches",
            path=file,
            config=config,
        )
        self.calls.append((file, config, uploaded))
        return uploaded


class FakeModels:
    def __init__(self, text="The answer is based on the supplied IPL file."):
        self.calls = []
        self.text = text

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(text=self.text)


class FakeClient:
    def __init__(self):
        self.files = FakeFiles()
        self.models = FakeModels()


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    path = tmp_path / "ipl_matches.csv"
    rows = [
        {
            "match_id": "1",
            "season": "2023",
            "team1": "Mumbai Indians",
            "team2": "Chennai Super Kings",
        },
        {
            "match_id": "2",
            "season": "2024",
            "team1": "Rajasthan Royals",
            "team2": "Kolkata Knight Riders",
        },
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def test_dataset_overview_reads_rows_and_fields(sample_csv):
    overview = get_dataset_overview(sample_csv)

    assert overview["row_count"] == 2
    assert overview["column_count"] == 4
    assert overview["season_count"] == 2
    assert overview["season_start"] == 2023
    assert overview["season_end"] == 2024
    assert overview["team_count"] == 4


def test_build_prompt_uses_history_and_current_question():
    prompt = build_prompt(
        "What about the next season?",
        history=[
            {"role": "user", "content": "Which team won in 2023?"},
            {"role": "assistant", "content": "Gujarat Titans."},
        ],
    )

    assert "Which team won in 2023?" in prompt
    assert "Gujarat Titans." in prompt
    assert "What about the next season?" in prompt
    assert "Use only the attached IPL CSV file" in prompt


def test_build_prompt_rejects_empty_question():
    with pytest.raises(ValueError, match="Please enter a question"):
        build_prompt("   ")


def test_bot_uploads_dataset_once_and_sends_question(sample_csv):
    client = FakeClient()
    bot = IPLChatbot(
        data_path=sample_csv,
        model="gemini-test-model",
        api_key="test-key",
        client=client,
    )

    first_answer = bot.ask("Which team won most matches?")
    second_answer = bot.ask("What about 2024?", history=[
        {"role": "user", "content": "Which team won most matches?"},
        {"role": "assistant", "content": first_answer},
    ])

    assert first_answer == "The answer is based on the supplied IPL file."
    assert second_answer == first_answer
    assert len(client.files.calls) == 1
    assert len(client.models.calls) == 2

    first_call = client.models.calls[0]
    assert first_call["model"] == "gemini-test-model"
    assert first_call["contents"][1] is bot.uploaded_dataset
    assert "Which team won most matches?" in first_call["contents"][0]
    assert client.files.calls[0][1]["mime_type"] == "text/csv"


def test_bot_requires_api_key_when_no_client_is_injected(sample_csv, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    bot = IPLChatbot(data_path=sample_csv, api_key=None)
    with pytest.raises(IPLChatError, match="API key not found"):
        bot.ask("Question")


def test_api_error_messages_are_simple():
    assert "temporarily unavailable" in friendly_error_message(RuntimeError("503 Service Unavailable"))
    assert "usage limit" in friendly_error_message(RuntimeError("429 RESOURCE_EXHAUSTED"))
    assert "API key" in friendly_error_message(RuntimeError("403 permission denied"))


def test_empty_gemini_answer_is_reported(sample_csv):
    client = FakeClient()
    client.models = FakeModels(text="  ")
    bot = IPLChatbot(
        data_path=sample_csv,
        api_key="test-key",
        client=client,
    )

    with pytest.raises(IPLChatError, match="empty answer"):
        bot.ask("Tell me about the dataset")


def test_dataset_is_uploaded_again_after_refresh_window(sample_csv):
    client = FakeClient()
    bot = IPLChatbot(
        data_path=sample_csv,
        api_key="test-key",
        client=client,
    )

    bot.prepare_dataset()
    bot.uploaded_dataset_at -= 46 * 60 * 60
    bot.prepare_dataset()

    assert len(client.files.calls) == 2
