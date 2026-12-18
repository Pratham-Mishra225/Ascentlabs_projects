"""Precomputed answers for the four suggested demo questions.

These answers were checked against the bundled IPL CSV. Selecting a suggested
question returns its saved answer locally and does not make a Gemini API call.
Custom questions continue to use the live Gemini backend when configured.
"""

from __future__ import annotations

import re


def _normalise(question: str) -> str:
    return re.sub(r"\s+", " ", (question or "").strip()).casefold()


SUGGESTED_QUESTIONS: tuple[str, ...] = (
    "Which team won the most matches in 2023?",
    "What was the highest first-innings score?",
    "Which player received the most Player of the Match awards?",
    "Which venues hosted the most matches?",
)


DEMO_ANSWERS: dict[str, str] = {
    _normalise("Which team won the most matches in 2023?"): (
        "Gujarat Titans recorded the most wins in the 2023 season, with **11 wins**. "
        "The supplied dataset contains 74 match records for that season."
    ),
    _normalise("What was the highest first-innings score?"): (
        "The highest first-innings score in the supplied dataset is **287 runs**. "
        "Sunrisers Hyderabad scored it against Royal Challengers Bengaluru at "
        "M Chinnaswamy Stadium, Bengaluru, on 15 April 2024. Sunrisers Hyderabad "
        "won the match."
    ),
    _normalise("Which player received the most Player of the Match awards?"): (
        "**AB de Villiers** received the most Player of the Match awards in the "
        "supplied dataset, with **25 awards**."
    ),
    _normalise("Which venues hosted the most matches?"): (
        "**Wankhede Stadium, Mumbai** hosted the most matches in the supplied "
        "dataset, with **132 matches**. Eden Gardens, Kolkata followed with 107. "
        "M Chinnaswamy Stadium, Bengaluru and Arun Jaitley Stadium, Delhi each "
        "recorded 104 matches."
    ),
}


def get_demo_answer(question: str) -> str | None:
    """Return a saved answer for a suggested question, otherwise ``None``."""
    return DEMO_ANSWERS.get(_normalise(question))
