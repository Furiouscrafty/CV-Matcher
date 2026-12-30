"""This module contains functions for matching job requirements with CVs."""

# Libraries
import sqlite3
from pathlib import Path
import re

# Important data
ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "skills.db"


# Functions
def match_requirements(cv: str, job_requirements: str, connection: sqlite3.Connection):
    """ Match the job requirements with the CV and return a dictionary 
    of found and missing requirements.

    Parameters: cv - the text extracted from the CV
    Parameters: job_requirements - the validated job advertisement
    Parameters: connection - the SQLite database connection
    """
    
    #Change parameters to lowercase for case-insensitive matching
    cv = " ".join(cv.lower().split())
    job_requirements = " ".join(job_requirements.lower().split())
    
    #Dictionary to store found and missing requirements
    requirements = {
    "found": set(),
    "missing": set(),
    "score": 0,
    }

    # Connect to the database and retrieve skills and aliases
    try:
        if not DATABASE.exists():
            print("Error: database file not found. Check the database path.")
            return None

        cursor = connection.cursor()
        cursor.execute("""
        SELECT s.name, a.alias
        FROM skills s
        LEFT JOIN aliases a ON a.skill_id = s.skill_id
        """)
        skills = cursor.fetchall()
    # Handle database connection errors
    except sqlite3.Error as e:
        print(f"Error accessing database: {e}")
        return None
    #incase of unexpected errors
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

    # Create a dictionary of skills and their aliases for matching
    terms = {}
    for name, alias in skills:
        terms.setdefault(name, {name.lower()})
        if alias:
            terms[name].add(alias.lower())

    #for loop
    for name, names in terms.items():
        if any(contains(term, job_requirements) for term in names):
            if any(contains(term, cv) for term in names):
                requirements["found"].add(name)
            else:
                requirements["missing"].add(name)

    total = len(requirements["found"]) + len(requirements["missing"])
    if total == 0:
        print("No skills found in the job advert")
        requirements["score"] = 0
        return None

    found = len(requirements["found"])
    requirements["score"] = round((found / total) * 100)
    return requirements


# Match each skill and its aliases against the CV and job requirements
def contains(term: str, text: str) -> bool:
    """Check if a term is present in the given text, considering word boundaries.
    
    Parameters: term - the skill or alias to search for
    Returns: True if the term is found in the text, False otherwise
    """

    pattern = rf"(?<!\w){re.escape(term)}(?![\w+#])"
    return re.search(pattern, text) is not None

