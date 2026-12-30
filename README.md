# ECON 21020 self-grade form (adapted from EE120-Course-Staff/selfgrade-form)

Changes relative to upstream:
- Cardinal scoring: students pick an integer number of points from 0 to the question's maximum.
- Every question can be optional (`"optional": true` in `src/data/assignmentData.json`); an optional question defaults to "Not self-graded".
- A comment is required whenever the score is strictly between 0 and the maximum.
- Autograder: questions graded by the TA are set when the autograder is built; they are ignored in the score, and every other question must be self-graded.

Per-pset workflow
1. Add the pset to `src/data/assignmentData.json` (all questions, `"optional": true`) and deploy the site (see upstream README).
2. After submissions close, decide the TA-graded questions and build the autograder:
   `cd autograder && python create-autograder.py "PSet 1" --ta-graded Q5.a Q6.a`
3. Upload the zip to the Gradescope autograder assignment. Set the assignment's total points to the self-graded points.
