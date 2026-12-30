"""This python module contains functions concerning the CV file
- opening and text extraction."""

from __future__ import annotations

# Required Libraries
from pathlib import Path
from typing import BinaryIO
from pypdf import PdfReader
from docx import Document
from docx.table import Table
from collections.abc import Iterator


# Functions
def open_file(filename: str)->BinaryIO| None:
    """Open a CV file in binary mode. Return None if it can't be opened.

    Parameters: filename - the path to the CV file to be opened
    Returns: the contents of the CV file in binary 
    mode, or None if the file can't be opened
    """


    try:
        # Open in binary mode and return the file object
        return open(filename, "rb")
    except FileNotFoundError: # The error I expected to be raised
        print("Error: the file does not exist.")
        return None
    except Exception as e: # Any other error when opening the file
        print(f"Unexpected Error: {e}")
        return None


def extract_text(filename: str) -> str | None:
    """Extract text from a PDF or .docx file and return it as a string.
    
    Parameters: filename - the path to the CV file to be read
    Returns: the text extracted from the CV file as a string, 
    or None if the file can't be read
    """


    file = open_file(filename)
    if file is None:
        return None

    with file:
        suffix = Path(filename).suffix.lower()
        try: # Extract text based on file type
            if suffix == ".pdf":
                text = "\n".join(page.extract_text() or "" for page in PdfReader(file).pages)
            elif suffix == ".docx":
                text = "\n".join(docx_lines(Document(file)))
            else:
                print("Error: please use a PDF or .docx file.")
                return None
        except Exception as e: 
            # Not sure what error may be raised when reading the file, so catch all exceptions
            print(f"Unexpected Error: {e}")
            return None

    # Check if any text was extracted from the file
    if not text.strip():
        print("Error: can't read any text from this file.")
        return None
    return text.lower()


# Made by Claude as I didn't know how to make the file extraction work with tables
def docx_lines(container) -> Iterator[str]:
    """Yield each line of text from a document or table cell.
    
    Parameters: container - a Document or Cell object
    Returns: an iterator over the lines of text in the container
    """

    # Iterate over the inner content of the container
    for item in container.iter_inner_content():
        if isinstance(item, Table):
            for row in item.rows:
                for cell in row.cells:
                    yield from docx_lines(cell)
        else:
            yield item.text