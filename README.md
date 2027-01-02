# ECON 21020 self-grade form (adapted from EE120-Course-Staff/selfgrade-form)

One shared Gatsby application serves the active academic quarter. It contains only public form code and assignment metadata, not student submissions, instructor grading notes, or solution files.

- Cardinal scoring: students pick an integer number of points from 0 to the question’s maximum.
- Every question can be optional (`"optional": true`); an optional question defaults to “Not self-graded”.
- The form does not request names or emails; Gradescope identifies students. Group members may jointly generate one JSON file, but each must upload it under their own account; individual reflections are encouraged.
- One brief reflection is required per submission; individual question comments are not required. Students select a below-full-credit self-graded question, or any self-graded question if all have full credit.
- The autograder excludes questions designated as TA-graded when the autograder is built; every other question must be self-graded.

## Quarter and PSet configuration

- `src/data/active-quarter.json` selects the active quarter (e.g. `Winter2027`).
- `src/data/<quarter>/pset-N.json` is the authoritative per-PSet form and autograder configuration. Register prepared assignments in that quarter’s `assignments.ts`.
- `src/data/assignments.ts` registers each configured quarter; only the active quarter is published. Keep earlier configuration files for reference.
- Use the quarter-specific page URL in Canvas, e.g. `/winter-2027/pset-1`. The short `/pset-1` URL remains an alias for the active quarter; do not use that alias in future quarter-specific student instructions.
- For a new quarter, copy the previous configuration directory, revise `course.json` (Canvas, Gradescope course, and PSet Journal links), the assignment metadata, questions, points and links, register the new directory and change the selector only when ready. Older configurations are retained in Git, not generated as live pages.

- The form links directly to the quarter’s Gradescope course (configured once in `course.json`) and directs students to **PSetN_sf**. There is no per-PSet Gradescope URL to maintain. Use this exact naming convention.

## Generate the autograder

```bash
cd autograder
python3 create-autograder.py "PSet 1" --quarter Winter2027 --ta-graded Q5.a Q6.a
```

Use the actual list of TA-graded questions. The script defaults to the active quarter if `--quarter` is omitted, checks the question names and prints the TA and self-grade point totals. Use `--output /path/to/assignment.zip` to select the ZIP location. Upload the ZIP to the Gradescope programming assignment and set its points to the reported self-graded maximum.

Instructor-only rubrics, sample submissions and ZIPs belong in the course’s private `Self-scoring/<quarter>/PSetN/` folder, outside this public Git repository. See `SETUP.md` for the workflow.

## Reflection report

After downloading and extracting the complete Gradescope submissions ZIP, install PyYAML if necessary (`python3 -m pip install PyYAML`), then run `python3 tools/reflection_report.py --assignment-folder /path/to/extracted --output /private/path/reflections.csv`. The CSV contains official Gradescope name, email, submission ID and score, alongside assignment, selected question, self-assigned score, maximum and reflection. Identity comes from `submission_metadata.yml`, not the submitted JSON. It reports missing reflections and warns of duplicate student/PSet pairs without silently discarding submissions. Store the report outside the public Git repository.
