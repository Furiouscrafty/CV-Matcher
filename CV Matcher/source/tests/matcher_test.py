"""Tests for matcher.py. They read your skills.db and don't change it."""

import sqlite3
import sys
from pathlib import Path

import pytest

# Let Python find matcher.py, in the project folder or in Scripts
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "Scripts")]

from matcher import DATABASE, contains, match_requirements  # noqa: E402


# Opens the database before each test that asks for it, then closes it
@pytest.fixture
def connection():
    assert DATABASE.exists(), f"Database not found at {DATABASE}"
    db = sqlite3.connect(DATABASE)
    yield db
    db.close()


# A whole word is found, but not one hidden inside a longer word
def test_contains_whole_words_only():
    assert contains("java", "i know java.")
    assert not contains("java", "i know javascript")


# "c" must not match "c#" or "c++"
def test_contains_symbols():
    assert not contains("c", "c# and c++")
    assert contains("c#", "experience with c#, sql")
    assert contains("c++", "c++ developer")


# The example from your test plan: 2 of 4 skills gives 50%
def test_half_match(connection):
    result = match_requirements(
        "Python, SQL", "Python, SQL, Git, Docker", connection
    )
    assert result == {
        "found": {"python": 1, "sql": 1},
        "missing": {"git", "docker"},
        "score": 50,
    }


# All skills present gives 100, none present gives 0
def test_full_and_zero_score(connection):
    assert match_requirements("Python", "Python", connection)["score"] == 100
    assert match_requirements("Cooking", "Python", connection)["score"] == 0


# 1 of 3 is 33.3, which should round to 33
def test_score_is_rounded(connection):
    result = match_requirements("Python", "Python, Git, Docker", connection)
    assert result["score"] == 33


# Different spellings count as the same skill
def test_aliases(connection):
    result = match_requirements("JS and Postgres", "JavaScript, PostgreSQL",
                                connection)
    assert result["found"] == {"javascript": 1, "postgresql": 1}


# A skill split over two lines is still found
def test_skill_split_over_lines(connection):
    result = match_requirements(
        "machine\nlearning", "Machine Learning", connection
    )
    assert result["score"] == 100


# An advert with no known skills returns None and prints a message
def test_no_skills_in_advert(connection, capsys):
    assert match_requirements("Python", "We like dogs", connection) is None
    assert "No skills found" in capsys.readouterr().out


# Each of these aliases should point to the named skill
@pytest.mark.parametrize("alias, skill", [
    ("ML", "machine learning"),
    ("unit tests", "unit testing"),
    ("code troubleshooting", "debugging"),
    ("application testing", "software testing"),
])
def test_alias_belongs_to_right_skill(connection, alias, skill):
    result = match_requirements(alias, alias, connection)
    assert skill in result["found"]
