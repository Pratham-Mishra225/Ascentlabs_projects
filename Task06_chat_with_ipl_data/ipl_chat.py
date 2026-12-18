"""Simple Gemini chatbot for the supplied IPL match dataset.

Gemini reads the uploaded CSV and answers in natural language.
This version does not create Pandas query plans or run AI-generated code.
"""

from __future__ import annotations

import csv
import os
import re
import time
from pathlib import Path
from typing import Any, Iterable, Mapping

try:
    from dotenv import load_dotenv
except ImportError:  # Environment variables can also be set in the terminal.
    load_dotenv = None


PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "data" / "ipl_matches.csv"
DEFAULT_MODEL = "gemini-3.8-flash"


class IPLChatError(RuntimeError):
    """A clear error that can be shown in the chat interface."""


def load_project_environment() -> Path | None:
    """Load .env from the project root, or from notebook/ for the old layout."""
    if load_dotenv is None:
        return None

    candidates = [
        PROJECT_DIR / ".env",
        PROJECT_DIR / "notebook" / ".env",
    ]
    for env_path in candidates:
        if env_path.is_file():
            load_dotenv(dotenv_path=env_path, override=False)
            return env_path
    return None


ENV_FILE = load_project_environment()


def get_api_key() -> str | None:
    """Read the Gemini key without displaying it."""
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def get_model_name() -> str:
    """Read the model name from the environment."""
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL


def get_dataset_overview(path: str | Path = DATA_PATH) -> dict[str, Any]:
    """Read basic CSV information for the app sidebar."""
    csv_path = Path(path)
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"IPL dataset not found at: {csv_path}. Keep the CSV in the data folder."
        )

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        row_count = 0
        seasons: set[str] = set()
        teams: set[str] = set()

        for row in reader:
            row_count += 1
            season = (row.get("season") or "").strip()
            if season:
                seasons.add(season)

            for column in ("team1", "team2"):
                team = (row.get(column) or "").strip()
                if team:
                    teams.add(team)

    if row_count == 0:
        raise ValueError("The IPL dataset is empty.")

    numeric_seasons = []
    for season in seasons:
        try:
            numeric_seasons.append(int(season))
        except ValueError:
            continue

    return {
        "file_name": csv_path.name,
        "file_size_kb": round(csv_path.stat().st_size / 1024, 1),
        "row_count": row_count,
        "column_count": len(columns),
        "columns": columns,
        "season_count": len(seasons),
        "season_start": min(numeric_seasons) if numeric_seasons else None,
        "season_end": max(numeric_seasons) if numeric_seasons else None,
        "team_count": len(teams),
    }


def build_prompt(
    question: str,
    history: Iterable[Mapping[str, str]] | None = None,
) -> str:
    """Build one clear prompt using recent chat messages for context."""
    cleaned_question = (question or "").strip()
    if not cleaned_question:
        raise ValueError("Please enter a question.")

    history_lines: list[str] = []
    for message in list(history or [])[-10:]:
        role = str(message.get("role", "")).strip().lower()
        content = str(message.get("content", "")).strip()
        if role in {"user", "assistant"} and content:
            speaker = "User" if role == "user" else "Assistant"
            history_lines.append(f"{speaker}: {content}")

    history_text = "\n".join(history_lines) if history_lines else "No earlier messages."

    return f"""
You are IPL Insights, a helpful assistant that answers questions about the
IPL match dataset attached to this message.

SOURCE RULES
- Use only the attached IPL CSV file and the conversation shown below.
- Do not use internet knowledge, memory, or outside cricket facts.
- Do not invent teams, players, scores, dates, venues, or statistics.
- Read the column names and values from the CSV before answering.
- If the dataset does not contain the information, say so clearly.
- Some rows may have missing values. Do not guess missing values.
- For exact counts, rankings, averages, or records, inspect the data carefully.
  If you cannot calculate a result reliably, say that you are not sure rather
  than making up a number.
- Mention the season or date range when it matters.
- Keep the answer clear and useful. Use short paragraphs or a small table
  when that makes the answer easier to understand.
- Do not claim that a result was calculated with Python or Pandas.

CHAT HISTORY
{history_text}

CURRENT QUESTION
{cleaned_question}
""".strip()


def friendly_error_message(error: BaseException) -> str:
    """Turn common Gemini API errors into messages a user can act on."""
    message = str(error)
    lowered = message.lower()

    if "503" in lowered or "service unavailable" in lowered or "overloaded" in lowered:
        return (
            "Gemini is temporarily unavailable (503). Your dataset and app may be fine. "
            "Please wait a little and try again."
        )
    if "429" in lowered or "quota" in lowered or "resource_exhausted" in lowered:
        return (
            "Gemini usage limit reached (429). Check the API quota and billing or wait "
            "for the limit to reset."
        )
    if "401" in lowered or "403" in lowered or "api key" in lowered or "permission" in lowered:
        return (
            "Gemini could not access the API. Check that your API key is correct and "
            "that the selected model is available to your account."
        )
    if "404" in lowered or "not found" in lowered:
        return (
            "The selected Gemini model or uploaded dataset file could not be found. "
            "Check GEMINI_MODEL and restart the app."
        )
    if "timeout" in lowered or "timed out" in lowered:
        return "The request took too long. Check your internet connection and try again."

    safe_message = re.sub(r"\s+", " ", message).strip()
    if len(safe_message) > 300:
        safe_message = safe_message[:297] + "..."
    return f"Gemini request failed: {safe_message or 'Unknown error.'}"


class IPLChatbot:
    """Upload the IPL CSV once and ask Gemini questions about it."""

    def __init__(
        self,
        data_path: str | Path = DATA_PATH,
        model: str | None = None,
        api_key: str | None = None,
        client: Any | None = None,
    ) -> None:
        self.data_path = Path(data_path)
        self.model = model or get_model_name()
        self.api_key = api_key or get_api_key()
        self.client = client
        self.uploaded_dataset: Any | None = None
        self.uploaded_dataset_at: float | None = None

        if not self.data_path.is_file():
            raise FileNotFoundError(
                f"IPL dataset not found at: {self.data_path}. "
                "Keep ipl_matches.csv inside the data folder."
            )

    def _get_client(self) -> Any:
        if self.client is not None:
            return self.client

        if not self.api_key:
            raise IPLChatError(
                "Gemini API key not found. Add GEMINI_API_KEY to your .env file "
                "and restart the app."
            )

        try:
            from google import genai
        except ImportError as exc:
            raise IPLChatError(
                "Gemini SDK is not installed. Run: python -m pip install -r requirements.txt"
            ) from exc

        self.client = genai.Client(api_key=self.api_key)
        return self.client

    def prepare_dataset(self) -> Any:
        """Upload the CSV to Gemini once for this chatbot session."""
        if (
            self.uploaded_dataset is not None
            and self.uploaded_dataset_at is not None
            and time.monotonic() - self.uploaded_dataset_at < 45 * 60 * 60
        ):
            return self.uploaded_dataset

        client = self._get_client()
        try:
            self.uploaded_dataset = client.files.upload(
                file=str(self.data_path),
                config={
                    "mime_type": "text/csv",
                    "display_name": "IPL Match Dataset",
                },
            )
        except Exception as exc:
            raise IPLChatError(f"Could not upload the IPL dataset. {friendly_error_message(exc)}") from exc

        self.uploaded_dataset_at = time.monotonic()
        return self.uploaded_dataset

    def ask(
        self,
        question: str,
        history: Iterable[Mapping[str, str]] | None = None,
    ) -> str:
        """Ask Gemini one question using the uploaded CSV as the source."""
        prompt = build_prompt(question, history)
        uploaded_dataset = self.prepare_dataset()
        client = self._get_client()

        try:
            response = client.models.generate_content(
                model=self.model,
                contents=[prompt, uploaded_dataset],
                config={"max_output_tokens": 1200},
            )
        except Exception as exc:
            raise IPLChatError(friendly_error_message(exc)) from exc

        answer = getattr(response, "text", None)
        if not answer or not str(answer).strip():
            raise IPLChatError(
                "Gemini returned an empty answer. Please ask the question in a different way."
            )

        return str(answer).strip()
