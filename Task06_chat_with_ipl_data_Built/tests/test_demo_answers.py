from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from demo_answers import DEMO_ANSWERS, SUGGESTED_QUESTIONS, get_demo_answer

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_DIR / "data" / "ipl_matches.csv"


def read_rows():
    with DATA_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def test_all_four_suggested_questions_have_saved_answers():
    assert len(SUGGESTED_QUESTIONS) == 4
    assert len(DEMO_ANSWERS) == 4
    for question in SUGGESTED_QUESTIONS:
        answer = get_demo_answer(question)
        assert answer
        assert "supplied dataset" in answer.lower()


def test_saved_2023_team_wins_answer_matches_csv():
    season_rows = [row for row in read_rows() if row["season"] == "2023"]
    rows_with_winner = [row for row in season_rows if row["winner"]]
    winners = Counter(row["winner"] for row in rows_with_winner)
    top_team, wins = winners.most_common(1)[0]
    answer = get_demo_answer(SUGGESTED_QUESTIONS[0])
    assert top_team == "Gujarat Titans"
    assert wins == 11
    assert top_team in answer
    assert "11 wins" in answer
    assert len(season_rows) == 74
    assert len(rows_with_winner) == 73  # One recorded match has no winner value.


def test_saved_highest_first_innings_answer_matches_csv():
    rows = read_rows()
    max_score = max(int(row["first_innings_runs"]) for row in rows)
    record = next(row for row in rows if int(row["first_innings_runs"]) == max_score)
    answer = get_demo_answer(SUGGESTED_QUESTIONS[1])
    assert max_score == 287
    assert record["team1"] == "Sunrisers Hyderabad"
    assert record["team2"] == "Royal Challengers Bengaluru"
    assert "287 runs" in answer
    assert "Sunrisers Hyderabad" in answer
    assert "Royal Challengers Bengaluru" in answer


def test_saved_player_of_match_answer_matches_csv():
    awards = Counter(
        row["player_of_match"]
        for row in read_rows()
        if row["player_of_match"].strip()
    )
    top_player, awards_count = awards.most_common(1)[0]
    answer = get_demo_answer(SUGGESTED_QUESTIONS[2])
    assert top_player == "AB de Villiers"
    assert awards_count == 25
    assert top_player in answer
    assert "25 awards" in answer


def test_saved_venue_answer_matches_csv():
    venues = Counter(row["venue"] for row in read_rows() if row["venue"].strip())
    top_venue, matches = venues.most_common(1)[0]
    answer = get_demo_answer(SUGGESTED_QUESTIONS[3])
    assert top_venue == "Wankhede Stadium, Mumbai"
    assert matches == 132
    assert top_venue in answer
    assert "132 matches" in answer


def test_question_matching_ignores_case_and_extra_whitespace():
    answer = get_demo_answer("  WHICH TEAM WON THE MOST MATCHES IN 2023?  ")
    assert answer is not None
    assert "Gujarat Titans" in answer


def test_unlisted_question_does_not_return_a_demo_answer():
    assert get_demo_answer("Who won the IPL final in 2022?") is None
