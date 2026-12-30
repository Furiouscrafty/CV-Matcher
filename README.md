# CV Matcher — V1

A Python-based CV matching application that compares a candidate's CV against job advertisements, identifies relevant skills and highlights missing requirements.

## Overview

CV Matcher V1 is a terminal-based application designed to help candidates evaluate how well their CV aligns with a particular job opportunity.

Users can upload a CV in PDF or DOCX format and paste a job advertisement into the terminal. The application processes both documents, identifies relevant skills using a predefined SQLite database and compares the results to calculate a compatibility score.

## Features

- **CV Upload:** Supports PDF and DOCX file formats.
- **Text Extraction:** Extracts readable text from uploaded CVs.
- **Job Advertisement Input:** Allows users to paste job descriptions directly into the terminal.
- **Input Validation:** Checks that job advertisements contain valid text.
- **Text Cleaning:** Removes unnecessary whitespace, converts HTML entities and standardises text.
- **Skill Identification:** Uses a SQLite database containing skills and alternative keywords (aliases).
- **Keyword Matching:** Compares skills identified in the CV against those requested in the job advertisement.
- **Match Scoring:** Calculates a compatibility score based on matching requirements.
- **Results:** Displays identified skills, missing requirements and an explanation of the match score.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| SQLite | Stores skills and alternative keywords |
| PyPDF | Extracts text from PDF documents |
| python-docx | Extracts text from Word documents |
| pytest | Automated testing |

## Project Structure

```text
CV-Matcher/
│
├── Scripts/
│   ├── extract.py
│   ├── job_input.py
│   └── matcher.py
│
├── Tests/
│   ├── extract_test.py
│   ├── job_input_test.py
│   └── matcher_test.py
│
├── source/
├── skills.db
├── main.py
└── README.md
```

## Database Design

The application uses an SQLite database containing two tables.

**Skills**

| Field | Type | Description |
|---|---|---|
| skill_id | INTEGER | Primary key |
| name | TEXT | Name of the skill |

**Aliases**

| Field | Type | Description |
|---|---|---|
| alias_id | INTEGER | Primary key |
| skill_id | INTEGER | Foreign key referencing Skills |
| alias | TEXT | Alternative name for a skill |

Each skill can have multiple aliases, allowing the application to recognise different ways of describing the same skill.

For example, `Python`, `Py` and `Python programming` can all refer to the same skill.

## Installation

### Requirements

- Python 3
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Furiouscrafty/CV-Matcher.git
```

### 2. Navigate to the project directory

```bash
cd CV-Matcher
```

### 3. Install dependencies

```bash
pip install pypdf python-docx pytest
```

### 4. Run the application

```bash
python main.py
```

## Testing

Automated tests are written using pytest.

Run the test suite using:

```bash
pytest -v
```

## Version Information

**Current Version: 1.0**

V1 focuses on the core CV matching functionality, including document extraction, job advertisement processing, skill identification and compatibility scoring. As a result, the program runs in terminal and doesn't feature a GUI.

## Author

**Furiouscrafty**

[GitHub Profile](https://github.com/Furiouscrafty)
