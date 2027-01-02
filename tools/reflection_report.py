"""Extract reflections from downloaded Gradescope JSON submissions into a private CSV."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

FIELDS = ["Student", "Email", "PSet", "Reflection question", "Self-assigned points", "Maximum points", "Reflection", "Source file"]


def spreadsheet_safe(value):
    """Prevent submitted text from being interpreted as a spreadsheet formula."""
    if value is None:
        return ""
    value = str(value)
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


def extract(source):
    for path in sorted(source.rglob("*.json")):
        try:
            form = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        if not isinstance(form, dict) or not isinstance(form.get("questions"), dict) or not isinstance(form.get("assignment"), str):
            continue  # e.g. Gradescope export metadata
        reflection = form.get("reflection")
        reflection = reflection if isinstance(reflection, dict) else {}
        question = reflection.get("question", "")
        scores = form["questions"].get(question, {}) if isinstance(question, str) else {}
        scores = scores if isinstance(scores, dict) else {}
        yield [form.get("name"), form.get("email"), form["assignment"], question,
               scores.get("grade"), scores.get("points"), reflection.get("text"), str(path.relative_to(source))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assignment-folder", required=True, type=Path, help="Folder containing the extracted submissions ZIP")
    parser.add_argument("--output", required=True, type=Path, help="Private output CSV path, outside the public Git repository")
    args = parser.parse_args()
    if not args.assignment_folder.is_dir():
        parser.error("Assignment folder does not exist")
    repo = Path(__file__).resolve().parents[1]
    if args.output.resolve().is_relative_to(repo):
        parser.error("Save the report outside the public Git repository")
    rows = list(extract(args.assignment_folder))
    if not rows:
        parser.error("No self-grade JSON submissions found")
    with args.output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        writer.writerows([spreadsheet_safe(value) for value in row] for row in rows)
    print(f"Exported {len(rows)} submissions to {args.output}")
    missing = sum(not isinstance(row[6], str) or not row[6].strip() for row in rows)
    if missing:
        print(f"Warning: {missing} submission(s) have no reflection; review these rows.")
    duplicate = sum(count > 1 for count in Counter((row[1], row[2]) for row in rows if row[1]).values())
    if duplicate:
        print(f"Warning: {duplicate} student/PSet pair(s) have more than one file. The report preserves every row; use the latest official Gradescope submission.")


if __name__ == "__main__":
    main()
