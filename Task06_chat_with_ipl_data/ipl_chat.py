"""Simple Gemini chatbot for the supplied IPL match dataset.

The CSV is uploaded to the Gemini Developer API Files API. Gemini reads the
file and produces a natural-language answer. This project does not execute
AI-generated code or build a custom query engine.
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
except ImportError:  # Environment variables can also be set in the shell.
    load_dotenv = None


PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "data" / "ipl_matches.csv"
DEFAULT_MODEL = "gemini-3.8-flash"
FILE_REUSE_SECONDS = 45 * 60 * 60  # Re-upload before Gemini's 48-hour file expiry.


class IPLChatError(RuntimeError):
    """An error that can be safely displayed in the chat interface."""


def load_project_environment() -> Path | None:
    """Load a project .env file without replacing existing shell variables."""
    if load_dotenv is None:
        return None

    candidates = (PROJECT_DIR / ".env", PROJECT_DIR / "notebook" / ".env")
    for env_path in candidates:
        if env_path.is_file():
            load_dotenv(dotenv_path=env_path, override=False)
            return env_path
    return None


ENV_FILE = load_project_environment()


def get_api_key() -> str | None:
    """Return the API key without printing or exposing its value."""
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def get_model_name() -> str:
    """Return the configured Gemini model name."""
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL


def get_dataset_overview(path: str | Path = DATA_PATH) -> dict[str, Any]:
    """Read basic dataset information for the Streamlit sidebar."""
    csv_path = Path(path)
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"IPL dataset not found: {csv_path}. Keep the CSV in the data folder."
        )

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        if not columns:
            raise ValueError("The IPL CSV does not contain a header row.")

        row_count = 0
        seasons: set[int] = set()
        teams: set[str] = set()
        for row in reader:
            row_count += 1
            raw_season = (row.get("season") or "").strip()
            try:
                seasons.add(int(float(raw_season)))
            except (TypeError, ValueError):
                pass
            for column in ("team1", "team2"):
                team = (row.get(column) or "").strip()
                if team:
                    teams.add(team)

    if row_count == 0:
        raise ValueError("The IPL dataset is empty.")

    return {
        "file_name": csv_path.name,
        "file_size_kb": round(csv_path.stat().st_size / 1024, 1),
        "row_count": row_count,
        "column_count": len(columns),
        "columns": columns,
        "season_count": len(seasons),
        "season_start": min(seasons) if seasons else None,
        "season_end": max(seasons) if seasons else None,
        "team_count": len(teams),
    }


def build_prompt(
    question: str,
    history: Iterable[Mapping[str, str]] | None = None,
) -> str:
    """Build a short prompt that keeps answers grounded in the attached CSV."""
    cleaned_question = (question or "").strip()
    if not cleaned_question:
        raise ValueError("Please enter a question.")
    if len(cleaned_question) > 1000:
        raise ValueError("Please keep your question under 1,000 characters.")

    history_lines: list[str] = []
    for message in list(history or [])[-8:]:
        role = str(message.get("role", "")).strip().lower()
        content = str(message.get("content", "")).strip()
        if role in {"user", "assistant"} and content:
            speaker = "User" if role == "user" else "Assistant"
            history_lines.append(f"{speaker}: {content[:1200]}")

    history_text = "\n".join(history_lines) if history_lines else "No earlier messages."
    return f"""You are IPL Insights, a data assistant for the CSV file attached to this request.

Follow these rules:
- Use only the attached IPL CSV and the recent conversation for context.
- Do not use outside cricket knowledge, web knowledge, or memory.
- Do not invent teams, players, scores, dates, venues, or statistics.
- If the requested information is not in the file, say that the dataset does not contain it.
- For exact totals, averages, rankings, and records, inspect the rows carefully.
- If you cannot determine an exact result confidently, say so instead of guessing.
- State the season or date range when it matters.
- Answer in simple English. Use a short table only when it makes the answer clearer.
- Do not claim that Python, Pandas, or NumPy calculated the answer.

Recent conversation:
{history_text}

Current question:
{cleaned_question}
""".strip()


def _status_code(error: BaseException) -> int | None:
    """Extract an HTTP status code from common Google SDK error shapes."""
    for candidate in (error, getattr(error, "response", None)):
        if candidate is None:
            continue
        for attribute in ("code", "status_code", "status"):
            value = getattr(candidate, attribute, None)
            try:
                if value is not None:
                    return int(value)
            except (TypeError, ValueError):
                continue
    match = re.search(r"\b(400|401|403|404|408|429|500|502|503|504|529)\b", str(error))
    return int(match.group(1)) if match else None


def friendly_error_message(error: BaseException) -> str:
    """Convert common API errors into short actions for the user."""
    code = _status_code(error)
    message = str(error).lower()

    if code == 503 or "overloaded" in message or "service unavailable" in message:
        return (
            "Gemini is temporarily unavailable (503). Your dataset and app may be fine. "
            "The request was retried a few times. Please wait a little and try again."
        )
    if code == 429 or "quota" in message or "resource_exhausted" in message:
        return (
            "Gemini usage limit reached (429). Check your API quota and billing in Google AI Studio, "
            "or wait until the limit resets."
        )
    if code in {401, 403} or "api key" in message or "permission" in message:
        return (
            "Gemini could not access the API. Check that your API key is correct and that "
            "the selected model is available to your project."
        )
    if code == 404:
        return (
            "Gemini could not find the selected model or uploaded dataset file. "
            "Check GEMINI_MODEL and start a new conversation."
        )
    if code in {408, 500, 502, 504, 529} or "timeout" in message or "timed out" in message:
        return "Gemini could not complete the request right now. Check your connection and try again."

    safe_message = re.sub(r"\s+", " ", str(error)).strip()
    if len(safe_message) > 240:
        safe_message = safe_message[:237] + "..."
    return f"Gemini request failed: {safe_message or 'Unknown error.'}"


class IPLChatbot:
    """Upload the IPL CSV once per session and ask Gemini questions about it."""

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
                f"IPL dataset not found: {self.data_path}. Keep ipl_matches.csv in the data folder."
            )

    def _get_client(self) -> Any:
        if self.client is not None:
            return self.client
        if not self.api_key:
            raise IPLChatError(
                "Gemini API key not found. Add GEMINI_API_KEY to your .env file and restart the app."
            )

        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise IPLChatError(
                "Gemini SDK is not installed. Run: python -m pip install -r requirements.txt"
            ) from exc

        # Use bounded retries for temporary server/network errors. Quota errors (429)
        # are reported directly instead of waiting through repeated retries.
        retry_options = types.HttpRetryOptions(
            attempts=4,
            initial_delay=1.0,
            max_delay=8.0,
            exp_base=2.0,
            jitter=0.4,
            http_status_codes=[408, 500, 502, 503, 504, 529],
        )
        http_options = types.HttpOptions(
            timeout=120_000,
            retry_options=retry_options,
        )
        self.client = genai.Client(api_key=self.api_key, http_options=http_options)
        return self.client

    def prepare_dataset(self) -> Any:
        """Upload the CSV and reuse it for 45 hours within this chatbot session."""
        if (
            self.uploaded_dataset is not None
            and self.uploaded_dataset_at is not None
            and time.monotonic() - self.uploaded_dataset_at < FILE_REUSE_SECONDS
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
            raise IPLChatError(
                f"Could not upload the IPL dataset. {friendly_error_message(exc)}"
            ) from exc

        self.uploaded_dataset_at = time.monotonic()
        return self.uploaded_dataset

    def ask(
        self,
        question: str,
        history: Iterable[Mapping[str, str]] | None = None,
    ) -> str:
        """Ask Gemini a question using the uploaded IPL CSV as context."""
        prompt = build_prompt(question, history)
        uploaded_dataset = self.prepare_dataset()
        client = self._get_client()

        try:
            from google.genai import types

            # Gemini 3.8 Flash counts internal thinking tokens against
            # max_output_tokens. A small cap can be exhausted before it writes
            # a visible answer. LOW thinking is suitable for straightforward
            # questions over this IPL CSV; 8192 leaves room for both reasoning
            # and the final answer.
            thinking_level = getattr(getattr(types, "ThinkingLevel", None), "LOW", "LOW")
            config = types.GenerateContentConfig(
                max_output_tokens=8192,
                # Keep Gemini 3's recommended default temperature (1.0).
                thinking_config=types.ThinkingConfig(
                    thinking_level=thinking_level,
                ),
            )
        except ImportError:
            # Useful for injected test clients; real users install google-genai.
            config = {
                "max_output_tokens": 8192,
                "thinking_config": {"thinking_level": "LOW"},
            }

        try:
            response = client.models.generate_content(
                model=self.model,
                contents=[prompt, uploaded_dataset],
                config=config,
            )
        except Exception as exc:
            raise IPLChatError(friendly_error_message(exc)) from exc

        # The SDK's convenience `response.text` property may be empty (or raise
        # when a candidate has no text parts). Inspect visible candidate parts as
        # a fallback, while never returning internal thought parts to the user.
        answer = None
        try:
            answer = getattr(response, "text", None)
        except (AttributeError, ValueError):
            answer = None

        if not answer or not str(answer).strip():
            visible_parts: list[str] = []
            candidates = getattr(response, "candidates", None) or []
            for candidate in candidates:
                content = getattr(candidate, "content", None)
                parts = getattr(content, "parts", None) or []
                for part in parts:
                    part_text = getattr(part, "text", None)
                    is_thought = bool(getattr(part, "thought", False))
                    if part_text and not is_thought:
                        visible_parts.append(str(part_text).strip())
            answer = "\n".join(part for part in visible_parts if part)

        if not answer or not str(answer).strip():
            candidates = getattr(response, "candidates", None) or []
            finish_reasons = []
            for candidate in candidates:
                reason = getattr(candidate, "finish_reason", None)
                if reason is not None:
                    finish_reasons.append(getattr(reason, "name", str(reason)))

            usage = getattr(response, "usage_metadata", None)
            thought_tokens = getattr(usage, "thoughts_token_count", None)
            output_tokens = getattr(usage, "candidates_token_count", None)
            details = []
            if finish_reasons:
                details.append("finish_reason=" + ",".join(finish_reasons))
            if thought_tokens is not None:
                details.append(f"thinking_tokens={thought_tokens}")
            if output_tokens is not None:
                details.append(f"answer_tokens={output_tokens}")
            diagnostic = "; ".join(details)

            if any(reason == "MAX_TOKENS" for reason in finish_reasons):
                message = (
                    "Gemini used its output-token limit before producing a visible answer. "
                    "The request is now configured with LOW thinking and a larger token limit. "
                    "Try the question again."
                )
            elif any(reason == "SAFETY" for reason in finish_reasons):
                message = (
                    "Gemini blocked this response with its safety filters. "
                    "Try rephrasing the question."
                )
            elif any(reason == "RECITATION" for reason in finish_reasons):
                message = (
                    "Gemini did not return an answer because its response was flagged for "
                    "possible source reproduction. Try rephrasing the question."
                )
            else:
                message = (
                    "Gemini returned no visible answer. Try the question again. "
                    "If this repeats, check the response diagnostics."
                )

            if diagnostic:
                message += f" ({diagnostic})"
            raise IPLChatError(message)

        return str(answer).strip()
