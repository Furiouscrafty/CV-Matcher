
"""Tests for job_input.py."""

import sys
from pathlib import Path

# Let Python find job_input.py, in the project folder or Scripts
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "Scripts")]

from job_input import input_requirements, advert_validation  # noqa: E402


# Tests for input_requirements()

# Checks that an empty advertisement returns None
def test_empty_advert(capsys):
    assert input_requirements("") is None
    assert "valid job advertisement" in capsys.readouterr().out


# Checks that an advertisement containing only spaces returns None
def test_spaces_only(capsys):
    assert input_requirements("     ") is None
    assert "valid job advertisement" in capsys.readouterr().out


# Checks that an advertisement containing only newlines returns None
def test_newlines_only(capsys):
    assert input_requirements("\n\n") is None
    assert "valid job advertisement" in capsys.readouterr().out


# Checks that None returns None
def test_none_advert(capsys):
    assert input_requirements(None) is None
    assert "valid job advertisement" in capsys.readouterr().out


# Checks that valid input is returned after cleaning
def test_valid_advert():
    advert = "PYTHON and SQL"
    assert input_requirements(advert) == "python and sql"


# Tests for advert_validation()

# Checks that HTML entities are decoded
def test_html_entities():
    advert = "Research &amp; Development"
    assert advert_validation(advert) == "research & development"


# Checks that tabs are replaced with spaces
def test_tabs():
    advert = "Python\tSQL"
    assert advert_validation(advert) == "python sql"


# Checks that consecutive spaces are reduced to one
def test_multiple_spaces():
    advert = "Python     SQL"
    assert advert_validation(advert) == "python sql"


# Checks that consecutive line breaks are reduced to one
def test_multiple_line_breaks():
    advert = "Python\n\n\nSQL"
    assert advert_validation(advert) == "python\nsql"


# Checks that leading and trailing whitespace is removed
def test_leading_trailing_whitespace():
    advert = "   Python and SQL   "
    assert advert_validation(advert) == "python and sql"


# Checks that uppercase letters are converted to lowercase
def test_lowercase():
    advert = "PYTHON AND SQL"
    assert advert_validation(advert) == "python and sql"


# Checks that multiple cleaning operations work together
def test_combined_cleaning():
    advert = "  PYTHON\t\t&amp;   SQL  \n\n\n"
    assert advert_validation(advert) == "python & sql"

