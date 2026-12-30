"""The python module allowing the user to input job requirements """

from __future__ import annotations

# Libraries
import html

# Functions
def input_requirements(advert: str) -> str | None:
    """Input the job advertisement from the user.

    Parameters: advert - the job advertisement input by the user
    Returns: the validated job advertisement, or None if it is invalid
    """

    if advert is None or advert.strip() == "": # If no input, return None
        print("Error: please provide a valid job advertisement.")
        return None
    else: # Validate the input and return it
        return advert_validation(advert)


def advert_validation(advert: str) -> str:
    """Validate the job advertisement input by the user.

    Parameters: advert - the job advertisement input by the user
    Returns: the validated job advertisement
    """
    
    # Remove HTML entities and unnecessary whitespace
    advert = html.unescape(advert)

    # Remove tabs and use the same line ending everywhere
    advert = advert.replace("\t", " ")
    advert = advert.replace("\r\n", "\n")

    # Remove extra spaces
    while "  " in advert:
        advert = advert.replace("  ", " ")

    # Remove extra newlines
    while "\n\n" in advert:
        advert = advert.replace("\n\n", "\n")

    # Strip leading and trailing whitespace and convert to lowercase
    advert = advert.strip()

    return advert.lower()