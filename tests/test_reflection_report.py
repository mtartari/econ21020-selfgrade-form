import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "tools" / "reflection_report.py"
spec = importlib.util.spec_from_file_location("reflection_report", path)
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class ReportTests(unittest.TestCase):
    def test_official_metadata_and_group(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "submission_123").mkdir()
            (root / "submission_metadata.yml").write_text("""---
submission_123:
  :submitters:
  - :name: Student One
    :email: one@example.invalid
  - :name: Student Two
    :email: two@example.invalid
  :score: 8
""")
            form = {"assignment": "PSet 1", "name": "Untrusted name", "email": "wrong@example.invalid",
                    "questions": {"Q1": {"grade": "8", "points": 10}},
                    "reflection": {"question": "Q1", "text": "A reflection."}}
            (root / "submission_123" / "form.json").write_text(json.dumps(form))
            rows = list(report.extract(root))
            self.assertEqual([r[:2] for r in rows], [["Student One", "one@example.invalid"], ["Student Two", "two@example.invalid"]])
            self.assertEqual(rows[0][-2:], ["submission_123", 8])
            form.pop("name"); form.pop("email")
            (root / "submission_123" / "form.json").write_text(json.dumps(form))
            self.assertEqual(list(report.extract(root)), rows)

    def test_refuse_missing_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "No Gradescope"):
                list(report.extract(Path(directory)))


if __name__ == "__main__":
    unittest.main()
