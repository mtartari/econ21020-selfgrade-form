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

6. **Update the question list.** Edit `src/data/assignmentData.json` on github.com (pencil icon): add the pset with all questions, each `"optional": true`; fill in `gradescopeLink` (see step 8) and `solutionsLink`. Commit; the site rebuilds by itself.
7. **After submissions close, build the autograder.** You need Python 3 on your computer.
   ```bash
   cd autograder
   python3 create-autograder.py "PSet 1" --ta-graded Q5.a Q6.a
   ```
   List the questions the TA graded after `--ta-graded`, using the names in the JSON file. This creates `selfgrade-autograder-pset-1.zip` in the `autograder` folder.

## Part C. Gradescope (once per pset)

8. In your Gradescope course click **Create Assignment → Programming Assignment**; name it `Pset1_sf`. Set the total points to the sum of the points of the self-graded questions. Under **Configure Autograder** upload the zip from step 7, then click **Update Autograder**. The assignment's URL is the `gradescopeLink` for step 6.
9. In Assignment Settings, allow resubmission until the due date, so students can overwrite an earlier upload. Gradescope uses the latest submission by default.
10. Link the assignment to Canvas as you already do for the other psets.

## Test before the term (strongly recommended)

Fill in the form for PSet 1 as a student, download the JSON, and upload it to a *test* `Pset1_sf` assignment (build the zip with a couple of `--ta-graded` questions). Check:
- the score and message look right;
- a TA-graded question left as "Not self-graded" is accepted, while a skipped self-graded question is rejected with a clear message;
- the site loads at the URL above.

I could not build or run the website here (no Node installed), so this test is the first time it will run.
