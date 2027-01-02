"""Extract reflections from downloaded Gradescope JSON submissions into a private CSV."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

FIELDS = ["Student", "Email", "PSet", "Reflection question", "Self-assigned points", "Maximum points", "Reflection", "Source file", "Gradescope submission ID", "Gradescope score"]


def spreadsheet_safe(value):
    """Prevent submitted text from being interpreted as a spreadsheet formula."""
    if value is None:
        return ""
    value = str(value)
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


def extract(source):
    """Use official export metadata, never the identity fields in a student file."""
    try:
        import yaml
    except ImportError as exc:
        raise ValueError("PyYAML is required: python3 -m pip install PyYAML") from exc

    metadata_files = [p for p in sorted(source.rglob("submission_metadata.yml"))
                      if not any(re.fullmatch(r"submission_\d+", parent.name)
                                 for parent in p.parents if parent != source)]
    if not metadata_files:
        raise ValueError("No Gradescope submission_metadata.yml found; extract the full export ZIP.")
    for metadata_file in metadata_files:
        try:
            metadata = yaml.safe_load(metadata_file.read_text(encoding="utf-8-sig"))
        except (OSError, yaml.YAMLError) as exc:
            raise ValueError(f"Cannot read {metadata_file.name}: {exc}") from exc
        if not isinstance(metadata, dict):
            raise ValueError(f"Invalid metadata in {metadata_file.name}")
        for submission_id, entry in metadata.items():
            if not isinstance(submission_id, str) or not re.fullmatch(r"submission_\d+", submission_id):
                raise ValueError("Invalid Gradescope submission ID in metadata.")
            if not isinstance(entry, dict):
                raise ValueError(f"Missing metadata for {submission_id}.")
            folder = metadata_file.parent / submission_id
            if not folder.is_dir():
                raise ValueError(f"Missing exported folder for {submission_id}.")
            submitters = entry.get(":submitters", entry.get("submitters"))
            if not isinstance(submitters, list) or not submitters:
                raise ValueError(f"No official submitters for {submission_id}.")

            forms = []
            for path in sorted(folder.rglob("*.json")):
                try:
                    form = json.loads(path.read_text(encoding="utf-8-sig"))
                except (OSError, UnicodeError, json.JSONDecodeError):
                    continue
                if isinstance(form, dict) and isinstance(form.get("questions"), dict) and isinstance(form.get("assignment"), str):
                    forms.append((path, form))
            if len(forms) != 1:
                raise ValueError(f"{submission_id}: expected one self-grade JSON file, found {len(forms)}; review export.")
            path, form = forms[0]
            reflection = form.get("reflection")
            reflection = reflection if isinstance(reflection, dict) else {}
            question = reflection.get("question", "")
            scores = form["questions"].get(question, {}) if isinstance(question, str) else {}
            scores = scores if isinstance(scores, dict) else {}
            for student in submitters:
                if not isinstance(student, dict):
                    raise ValueError(f"Invalid submitter metadata for {submission_id}.")
                name = student.get(":name", student.get("name"))
                email = student.get(":email", student.get("email"))
                if not isinstance(name, str) or not name.strip() or not isinstance(email, str) or not email.strip():
                    raise ValueError(f"Missing official name or email for {submission_id}.")
                yield [name.strip(), email.strip(), form["assignment"], question,
                       scores.get("grade"), scores.get("points"), reflection.get("text"),
                       str(path.relative_to(source)), submission_id, entry.get(":score", entry.get("score"))]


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
    try:
        rows = list(extract(args.assignment_folder))
    except ValueError as exc:
        parser.error(str(exc))
    if not rows:
        parser.error("No self-grade JSON submissions found")
    with args.output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        writer.writerows([spreadsheet_safe(value) for value in row] for row in rows)
    print(f"Exported {len(rows)} student-submission records to {args.output}")
    missing = sum(not isinstance(row[6], str) or not row[6].strip() for row in rows)
    if missing:
        print(f"Warning: {missing} submission(s) have no reflection; review these rows.")
    duplicate = sum(count > 1 for count in Counter((row[1], row[2]) for row in rows if row[1]).values())
    if duplicate:
        print(f"Warning: {duplicate} student/PSet pair(s) have more than one file. The report preserves every row; use the latest official Gradescope submission.")


if __name__ == "__main__":
    main()
