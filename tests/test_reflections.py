import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('selfgrade_autograder', ROOT / 'autograder/autograder/run_autograder.py')
GRADER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GRADER)
TA = ['Q6.a','Q6.b','Q7'] + [f'Q11.{letter}' for letter in 'abcdefghi']


class TestReflection(unittest.TestCase):
    def setUp(self):
        self.assignment = json.loads((ROOT/'src/data/Winter2027/pset-1.json').read_text())
        self.assignment['taGraded'] = TA
        self.full = {'assignment':'PSet 1','name':'Synthetic Test','email':'synthetic@example.invalid',
                     'questions':{q['name']:{'grade':'skip' if q['name'] in TA else str(q['points']), 'points':q['points']} for q in self.assignment['questions']},
                     'reflection':{'question':'Q1','text':'Synthetic reflection for a full-credit answer.'}}

    def grade(self, submission):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); (p/'submission').mkdir(); (p/'assignment.json').write_text(json.dumps(self.assignment)); (p/'submission/form.json').write_text(json.dumps(submission))
            results=[]; original=GRADER.write_result
            try:
                GRADER.write_result=lambda score, output:results.append((score, output))
                GRADER.grade(str(p/'submission'),str(p/'assignment.json'))
            finally:
                GRADER.write_result=original
            self.assertEqual(len(results),1)
            return results[0]

    def test_no_identity_fields_required(self):
        submission = copy.deepcopy(self.full)
        submission.pop("name")
        submission.pop("email")
        self.assertEqual(self.grade(submission)[0], 60)

    def test_all_full_credit(self): self.assertEqual(self.grade(self.full)[0],60)
    def test_partial_credit_without_comments(self):
        data=copy.deepcopy(self.full); data['questions']['Q1']['grade']='4'; self.assertEqual(self.grade(data)[0],59)
    def test_zero_is_eligible_for_reflection(self):
        data=copy.deepcopy(self.full); data['questions']['Q1']['grade']='0'; self.assertEqual(self.grade(data)[0],55)
    def test_missing_reflection(self):
        data=copy.deepcopy(self.full); del data['reflection']; score,msg=self.grade(data); self.assertEqual(score,0); self.assertIn('reflection is required',msg)
    def test_whitespace_reflection(self):
        data=copy.deepcopy(self.full); data['reflection']['text']='  \n '; self.assertEqual(self.grade(data)[0],0)
    def test_ta_question_not_eligible(self):
        data=copy.deepcopy(self.full); data['reflection']['question']='Q6.a'; score,msg=self.grade(data); self.assertEqual(score,0); self.assertIn('not a question graded by the TA',msg)
    def test_full_credit_question_not_eligible_if_other_is_partial(self):
        data=copy.deepcopy(self.full); data['questions']['Q2']['grade']='9'; score,msg=self.grade(data); self.assertEqual(score,0); self.assertIn('did not earn full points',msg)
    def test_missing_self_grade(self):
        data=copy.deepcopy(self.full); data['questions']['Q1']['grade']='skip'; score,msg=self.grade(data); self.assertEqual(score,0); self.assertIn('must self-grade it',msg)
    def test_wrong_points(self):
        data=copy.deepcopy(self.full); data['questions']['Q1']['points']='invalid'; self.assertEqual(self.grade(data)[0],0)

if __name__=='__main__': unittest.main()
