"""Where code will be executed """

# Libraries
import sqlite3
from Scripts import extract, job_input, matcher

# Functions
def main():
    cv = extract.extract_text(input("Enter the path to the CV file: "))
    if cv is None:
        return

    print("Paste the job advertisement, then type END on a new line:")
    lines = []
    while (line := input()) != "END":
        lines.append(line)

    job = job_input.input_requirements("\n".join(lines))
    if job is None:
        return

    connection = sqlite3.connect(matcher.DATABASE)
    result = matcher.match_requirements(cv, job, connection)
    connection.close()

    if result is not None:
        print(f"Match score: {result['score']}%")
        print("Found:", ", ".join(sorted(result["found"])))
        print("Missing:", ", ".join(sorted(result["missing"])))

#Main Program
status = True
while status:
    main()
    status = input("Do you want to run the program again? (y/n): ").lower() == "y" or input("Do you want to run the program again? (y/n): ").lower() == "yes"
