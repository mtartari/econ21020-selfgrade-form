import React, { useState } from 'react';
import * as homeworkFormStyles from "../styles/SelfGradeForm.module.css";
import ExternalLink from "./externalLink";
import { AssignmentType } from '../types';
import { selfGradeAssignmentName } from '../selfGradeAssignmentName';

interface PageContextType {
  assignment: AssignmentType;
  journalLink: string;
  gradescopeLink: string;
}

type QuestionScore = { grade: string | null; points: number };
const SKIP = "skip";
const scoreOptions = (points: number) => Array.from({ length: Math.floor(points) + 1 }, (_, i) => i);

export default function SelfGradeForm({ pageContext }: { pageContext: PageContextType }) {
  const { assignment, journalLink, gradescopeLink } = pageContext;
  const [questions, setQuestions] = useState<Record<string, QuestionScore>>(() =>
    assignment.questions.reduce<Record<string, QuestionScore>>((result, question) => {
      result[question.name] = { grade: question.optional ? SKIP : null, points: question.points };
      return result;
    }, {})
  );
  const [reflectionQuestion, setReflectionQuestion] = useState("");
  const [reflectionText, setReflectionText] = useState("");
  const [formError, setFormError] = useState("");
  const [formObj, setFormObj] = useState<object | null>(null);

  const selfGradedQuestions = assignment.questions.filter(question => {
    const grade = questions[question.name].grade;
    return grade !== null && grade !== SKIP;
  });
  const questionsBelowFullCredit = selfGradedQuestions.filter(question =>
    Number(questions[question.name].grade) < question.points
  );
  const reflectionOptions = questionsBelowFullCredit.length > 0 ? questionsBelowFullCredit : selfGradedQuestions;
  const selectedReflection = reflectionOptions.some(q => q.name === reflectionQuestion) ? reflectionQuestion : "";

  const updateQuestion = (questionName: string, grade: string) => {
    setQuestions(previous => ({ ...previous, [questionName]: { ...previous[questionName], grade } }));
    setFormError("");
    setFormObj(null);
  };

  const downloadObjectAsJson = (exportObj: object, exportName: string) => {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(exportObj));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", exportName + ".json");
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };

  const submitForm = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!e.currentTarget.reportValidity()) return;
    if (!selectedReflection || !reflectionText.trim()) {
      setFormError("Please choose a self-graded question and complete your reflection.");
      return;
    }
    const newFormObj = {
      assignment: assignment.name,
      questions,
      reflection: { question: selectedReflection, text: reflectionText.trim() }
    };
    downloadObjectAsJson(newFormObj, assignment.pageName + "-selfgrade");
    setFormObj(newFormObj);
    setFormError("");
  };

  return (
    <div className={homeworkFormStyles.homeworkFormWrapper}>
      <div className={homeworkFormStyles.title}>{assignment.name} Self-Grade</div>
      <div className={homeworkFormStyles.description}>
        <section className={homeworkFormStyles.infoPanel}>
          <h2 className={homeworkFormStyles.panelTitle}>Useful links</h2>
          <ul className={homeworkFormStyles.usefulLinks}>
            <li><ExternalLink href={assignment.solutionsLink}>Solutions and grading rubric</ExternalLink></li>
            <li><ExternalLink href={journalLink}>PSet Journal — questions graded by the TA</ExternalLink></li>
            <li><ExternalLink href={gradescopeLink}>Gradescope course</ExternalLink> — to submit your self-grade, open <strong>{selfGradeAssignmentName(assignment.name)}</strong>. Log in with your UChicago Gradescope account.</li>
          </ul>
        </section>
        <section className={homeworkFormStyles.infoPanel}>
          <h2 className={homeworkFormStyles.panelTitle}>How to complete this form</h2>
          <ol className={homeworkFormStyles.instructionSteps}>
            <li>Using the posted solutions and grading rubric, self-grade each question by selecting the number of points you earned, from 0 up to the maximum shown.</li>
            <li>Questions are initially set to <i>Not self-graded</i> wherever that option is available. <strong>Leave a question set to <i>Not self-graded</i> only if it is graded by the TA</strong>, as indicated in the PSet Journal.</li>
            <li>At the end of the form, you are asked to write a brief reflection on one of the self-graded questions.</li>
            <li>Click <strong>Generate Self-Grade</strong> to download your JSON file, then submit that file to the corresponding Gradescope assignment under your own account.</li>
          </ol>
          <div className={homeworkFormStyles.groupInstructions}>
            <p><strong>If you submitted this PSet as a group:</strong> We encourage each group member to complete the self-grading form individually for two reasons.</p>
            <p>First, self-grading is designed to encourage you to review the solutions and consolidate your understanding. Remember that PSets are part of the exam material. Reviewing them shortly after completing them, and making a note of any mistakes or misunderstandings, will minimize the time you need to spend reviewing PSet material when preparing for exams.</p>
            <p>Second, the reflection is an opportunity to think about what <em>you</em> learned from reviewing the solutions and grading rubric.</p>
            <p>That said, you may complete the form jointly. In that case, one group member should generate the JSON file and share it with the other members. Each student must then submit that file to Gradescope under their own account.</p>
          </div>
        </section>
        <section className={homeworkFormStyles.warningPanel}>
          <h2 className={homeworkFormStyles.panelTitle}>Important notes</h2>
          <ul className={homeworkFormStyles.importantNotes}>
            <li>The form cannot save partial work. Complete it in one sitting, using your own notes to prepare your scores beforehand.</li>
            <li><strong>Keep this form open in your browser until the autograder confirms your self-graded score.</strong> If, after submitting your JSON file, you realize that it contains a mistake (for example, the autograder informs you that your self-grading is incomplete), return to the open form, correct your entries, generate a new JSON file, and resubmit it to Gradescope. If you have closed or refreshed the form, you may need to complete it again. Repeat this process before the deadline until the autograder confirms your self-graded score rather than reporting a validation error.</li>
          </ul>
        </section>
      </div>
      <form id="selfGradeForm" onSubmit={submitForm}>
        <div className={homeworkFormStyles.sectionTitle}>Self-Grading Questions</div>
        {assignment.questions.map(question => (
          <div className={homeworkFormStyles.inputField} key={question.name}>
            <div><strong>{question.name}</strong>{question.label ? ` — ${question.label}` : ""} <span className={homeworkFormStyles.questionPoints}>({question.points} {question.points === 1 ? "point" : "points"})</span></div>
            {question.optional && <div className="form-check form-check-inline">
              <input className="form-check-input" type="radio" name={`${question.name}-inlineRadioOptions`} id={`${question.name}-skip`} value={SKIP} checked={questions[question.name].grade === SKIP} onChange={e => updateQuestion(question.name, e.target.value)} />
              <label className="form-check-label" htmlFor={`${question.name}-skip`}>Not self-graded</label>
            </div>}
            {scoreOptions(question.points).map(score => (
              <div className="form-check form-check-inline" key={score}>
                <input className="form-check-input" type="radio" name={`${question.name}-inlineRadioOptions`} id={`${question.name}-${score}`} value={score} checked={questions[question.name].grade === String(score)} onChange={e => updateQuestion(question.name, e.target.value)} required={!question.optional} />
                <label className="form-check-label" htmlFor={`${question.name}-${score}`}>{score}</label>
              </div>
            ))}
          </div>
        ))}
        <div className={homeworkFormStyles.sectionTitle}>Reflection on your work (required)</div>
        <div className={homeworkFormStyles.inputField}>
          <p>Choose one of the self-graded questions for which you did not earn full points.</p>
          <ul>
            <li>What was incorrect, incomplete, or missing in your original answer?</li>
            <li>What do you understand now, after reviewing the solutions and grading rubric, that was not clear to you before?</li>
          </ul>
          <p>If you earned full points on all self-graded questions, choose a question for which reviewing the solutions or grading rubric helped you gain a new insight or appreciate a different approach. For example, reflect on a more concise answer, a clearer explanation, a more effective choice of notation, or a better way to structure a proof. Explain what you learned and how it might improve your own work.</p>
          <div className="form-group mb-3">
            <label htmlFor="reflectionQuestion">Question number</label>
            <select className="form-select" id="reflectionQuestion" key={reflectionOptions.map(q => q.name).join("|")} value={selectedReflection} onChange={e => { setReflectionQuestion(e.target.value); setFormObj(null); setFormError(""); }} required>
              <option value="">{reflectionOptions.length ? "Choose a question" : "Enter your self-graded scores above first"}</option>
              {reflectionOptions.map(q => <option key={q.name} value={q.name}>{q.name}{q.label ? ` — ${q.label}` : ""}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="reflectionText">Your reflection</label>
            <textarea className="form-control" id="reflectionText" rows={4} placeholder="Write a brief reflection (2–4 sentences)." value={reflectionText} onChange={e => { setReflectionText(e.target.value); setFormObj(null); setFormError(""); }} required />
          </div>
        </div>
        {formError && <div className="alert alert-danger" role="alert">{formError}</div>}
        <button id="submitButton" className={`btn btn-primary ${homeworkFormStyles.submitButton}`} type="submit">GENERATE SELF-GRADE</button>
        <label className="form-text text-muted" htmlFor="submitButton">Pressing this button will generate and download the JSON Self-Grade file (which you should then submit to Gradescope → {selfGradeAssignmentName(assignment.name)} under your own account).</label>
      </form>
      {formObj && <div>
        <hr />
        <div>If you encounter issues with downloading the file, feel free to copy the below JSON into a JSON file and submit that to the Gradescope assignment.</div>
        <pre className={homeworkFormStyles.jsonOutput}>{JSON.stringify(formObj, null, 2)}</pre>
      </div>}
    </div>
  );
}
