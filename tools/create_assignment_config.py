"""Extract a self-grade question list from an instructor's R Markdown solutions.

Only question identifiers, point values and plain-text heading labels are exported;
no solution text is copied. Review the output against Gradescope before registering it.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$")
QUESTION = r"Q\d+(?:\.[a-z]+)*"
POINT_HEADING = re.compile(rf"^\((\d+)\s*p\)\s+({QUESTION})(?![\w.])\s*:?\s*(.*)$", re.I)
QUESTION_HEADING = re.compile(rf"^(?:\([^)]*\)\s*)?{QUESTION}\b", re.I)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def parse_questions(source):
    headings = {}
    problems = []
    fence = None
    for line_no, line in enumerate(source.splitlines(), 1):
        match = FENCE.match(line)
        if match:
            marker = match[1]
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not line[match.end():].strip():
                fence = None
            continue
        if fence is not None:
            continue
        heading = HEADING.match(line)
        if not heading:
            continue
        body = heading[1]
        match = POINT_HEADING.fullmatch(body)
        if not match:
            if QUESTION_HEADING.match(body):
                problems.append(f"Line {line_no}: question heading has no single integer point value or unsupported numbering: {body}")
            continue
        points, name, label = match.groups()
        name = "Q" + name[1:].lower()
        if re.search(rf"(?:\+|\band\b|,)\s*{QUESTION}\b", label, re.I):
            problems.append(f"Line {line_no}: possible combined question heading; split or review: {body}")
            continue
        if name in headings:
            problems.append(f"Line {line_no}: duplicate {name} (first on line {headings[name][2]})")
            continue
        # The existing form renders plain text, not LaTeX. Omit technical labels
        # that would otherwise display raw markup, and leave them for manual review.
        label = "" if re.search(r"[\\$`{}]|\*\*|<[^>]*>", label) else label.strip()
        headings[name] = (int(points), label, line_no)

    if not headings:
        problems.append("No supported question headings found.")
    leaves = []
    for name, (points, label, line_no) in headings.items():
        children = [other for other in headings if other.rpartition(".")[0] == name]
        descendants = [other for other in headings if other.startswith(name + ".")]
        if descendants:
            if not children or any(
                not any(other == child or other.startswith(child + ".") for child in children)
                for other in descendants
            ):
                problems.append(f"Line {line_no}: {name} has a missing intermediate heading.")
            subtotal = sum(headings[child][0] for child in children)
            if subtotal != points:
                problems.append(f"Line {line_no}: {name} says {points} points; direct subquestions sum to {subtotal}.")
        else:
            leaves.append({"name": name, "points": points, "label": label, "optional": True})
        parent = name.rpartition(".")[0]
        if parent and parent not in headings:
            problems.append(f"Line {line_no}: {name} has no heading for its parent {parent}.")
    if problems:
        raise ValueError("\n".join(problems))
    return leaves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("solutions", type=Path, help="Path to the solutions Rmd")
    parser.add_argument("--pset", type=int, required=True, help="Problem set number")
    parser.add_argument("--solutions-link", default="", help="Actual student-facing solutions/rubric URL")
    parser.add_argument("--output", type=Path, help="Destination JSON; omit to check and list questions only")
    parser.add_argument("--draft", action="store_true", help="Permit an empty solutions link for private review only")
    parser.add_argument("--expected-total", type=int, default=100, help="Advisory reference total, never enforced")
    args = parser.parse_args()
    if args.pset < 1 or args.expected_total < 0:
        parser.error("PSet number must be positive and reference total nonnegative.")
    if args.solutions_link and not re.fullmatch(r"https?://[^\s]+", args.solutions_link):
        parser.error("Provide the actual http(s) solutions link.")
    if args.output and not args.solutions_link and not args.draft:
        parser.error("Supply --solutions-link or use --draft for a private draft.")
    try:
        questions = parse_questions(args.solutions.read_text(encoding="utf-8-sig"))
        total = sum(q["points"] for q in questions)
        for q in questions:
            print(f"{q['name']:12s} {q['points']:3d}  {q['label']}")
        print(f"\n{len(questions)} gradable questions; total = {total} points.")
        if total != args.expected_total:
            print(f"NOTE: Reference total is {args.expected_total}; actual total is {total}. Extra points are allowed; verify that difference is intentional.")
        if args.output:
            if args.output.suffix != ".json":
                raise ValueError("Output must have a .json extension.")
            assignment = {"name": f"PSet {args.pset}", "solutionsLink": args.solutions_link,
                          "pageName": f"pset-{args.pset}", "questions": questions}
            # Don't overwrite a reviewed configuration.
            with args.output.open("x", encoding="utf-8") as file:
                json.dump(assignment, file, indent=2, ensure_ascii=False)
                file.write("\n")
            print(f"Created {args.output}" + (" (private draft; do not register yet)" if not args.solutions_link else " (review before registration)"))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
