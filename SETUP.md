# Setup: from this folder to a working self-grade form

You do this once. Afterwards, each pset is steps 6 and 7 only.

## Part A. Put the form online (GitHub Pages)

1. **Create the repository.** On github.com click **+ → New repository**.
   - Name: `econ21020-selfgrade-form` (this exact name is already set in `gatsby-config.ts`; if you choose another name, edit `pathPrefix` there to `/<your-name>`).
   - Visibility: **Public** (GitHub Pages on a free account requires it). The repository contains only code and question lists, no student data and no solutions.
   - Leave "Add a README" etc. unchecked.
2. **Upload the files.** On the empty repository page click **uploading an existing file**, then drag in the *contents* of this folder (not the folder itself). Make sure `.github` (hidden folder) is included; if your browser's file picker hides it, use GitHub Desktop or the terminal:
   ```bash
   cd <this folder>
   git init -b main
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/mtartari/econ21020-selfgrade-form.git
   git push -u origin main
   ```
3. **Turn on Pages.** Repository **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. **Wait for the build.** Open the **Actions** tab. The workflow "Deploy Gatsby site to Pages" starts automatically on every push to `main` (about 2–4 minutes). If it fails, open the run and send me the log.
5. **Open the site:** `https://mtartari.github.io/econ21020-selfgrade-form/` (index) and `.../pset-1` (the form).

## Part B. For each pset

6. **Update the question list.** Create `src/data/<quarter>/pset-N.json` as a single assignment object (copy `src/data/Winter2027/pset-1.json` as a starting point). Update the name, pageName, all questions (each `"optional": true`), and `solutionsLink`. Register it with an import and array entry in `src/data/<quarter>/assignments.ts`. For a new quarter, update its `course.json` with the Canvas course, Gradescope course, and PSet Journal links, then register the quarter in `src/data/assignments.ts` and switch `src/data/active-quarter.json` only when ready. Commit the changes; the site rebuilds by itself. Use the quarter-specific URL (e.g. `/winter-2027/pset-1`) in Canvas; `/pset-1` is a legacy alias for the active quarter.
   To extract the questions from a solutions Rmd rather than entering them by hand, run from the repository root:
   ```bash
   python3 tools/create_assignment_config.py "/path/to/PSet2_Solutions.Rmd" --pset 2
   ```
   This lists the separately gradable questions and actual total; 100 points is an advisory reference (extra points are allowed). The script rejects duplicate, unsupported or inconsistent question headings instead of silently guessing. Once reviewed, add `--solutions-link "ACTUAL_URL" --output src/data/Winter2027/pset-2.json` to create the configuration. Use `--draft --output /private/path/pset-2-draft.json` when the solutions URL is not ready; do not register that draft. Headings containing LaTeX have blank labels for manual review. For compound headings with multiple point values, split them into individual headings or review the configuration manually. Register only finalized configurations.
7. **After submissions close, build the autograder.** You need Python 3 on your computer.
   ```bash
   cd autograder
   python3 create-autograder.py "PSet 1" --quarter Winter2027 --ta-graded Q5.a Q6.a
   ```
   List the questions the TA graded after `--ta-graded`, using the names in the JSON file. This creates `selfgrade-autograder-pset-1.zip` in the `autograder` folder. The script reads the selected quarter’s per-PSet configuration directly (defaults to the active quarter) and prints the TA and self-grade totals. Use `--output /path/to/assignment.zip` to put the ZIP directly in the course’s private `Self-scoring/<quarter>/PSetN/` folder (outside the Git repository).

## Part C. Gradescope (once per pset)

8. In your Gradescope course click **Create Assignment → Programming Assignment**; name it `PSet1_sf`. Set the total points to the sum of the points of the self-graded questions. Under **Configure Autograder** upload the zip from step 7, then click **Update Autograder**. Use the naming convention `PSetN_sf` in Canvas and Gradescope; the form directs students to the quarter’s Gradescope course and derives the assignment name automatically. No individual Gradescope URLs are needed.
9. In Assignment Settings, allow resubmission until the due date, so students can overwrite an earlier upload. Gradescope uses the latest submission by default.
10. Link the assignment to Canvas as you already do for the other psets.

## Test before the term (strongly recommended)

Fill in the form for PSet 1 as a student, download the JSON, and upload it to a *test* `Pset1_sf` assignment (build the zip with a couple of `--ta-graded` questions). Check:
- the score and message look right;
- a partial-credit response works with no individual comments, a valid reflection is required, and a full-credit submission can reflect on any self-graded question;
- a TA-graded question left as "Not self-graded" is accepted, while a skipped self-graded question is rejected with a clear message;
- the site loads at the URL above.

The original PSet 1 deployment passed these tests on January 2, 2027, including Canvas score transfer. Repeat a build and end-to-end check after changes to the application.

## Collect the reflections

Download and extract the complete Gradescope submissions ZIP, install PyYAML if necessary (`python3 -m pip install PyYAML`), then run `python3 tools/reflection_report.py --assignment-folder /path/to/extracted --output /private/path/reflections.csv` from the repository. Keep the resulting CSV outside the public repository. The report joins each current JSON to its official submitters in `submission_metadata.yml`, producing one row per student. It includes missing reflections and flags duplicates. Do not use student-entered identifiers; the form no longer requests them.
