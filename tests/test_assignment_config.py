import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "tools" / "create_assignment_config.py"
spec = importlib.util.spec_from_file_location("create_assignment_config", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ConfigTests(unittest.TestCase):
    def test_nested_subquestions_no_double_counting(self):
        qs = module.parse_questions("## (5p) Q1\n### (1p) Q1.a\n### (4p) Q1.b\n#### (2p) Q1.b.i\n#### (2p) Q1.b.ii")
        self.assertEqual([(q["name"], q["points"]) for q in qs], [("Q1.a", 1), ("Q1.b.i", 2), ("Q1.b.ii", 2)])

    def test_bonus_points_and_zero_points(self):
        qs = module.parse_questions("## (100p) Q1\n## (5p) Q2 Bonus\n## (0p) Q3")
        self.assertEqual(sum(q["points"] for q in qs), 105)

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            module.parse_questions("## (2p) Q1\n## (2p) Q1")

    def test_subtotal(self):
        with self.assertRaisesRegex(ValueError, "sum to"):
            module.parse_questions("## (5p) Q1\n### (3p) Q1.a")

    def test_missing_parent(self):
        with self.assertRaisesRegex(ValueError, "no heading for its parent"):
            module.parse_questions("### (3p) Q1.a")

    def test_combined_heading(self):
        with self.assertRaisesRegex(ValueError, "unsupported numbering"):
            module.parse_questions("## (1p + 2p) Q1 and Q2")

    def test_missing_points(self):
        with self.assertRaisesRegex(ValueError, "no single integer"):
            module.parse_questions("## Q1 Missing points")

    def test_ignore_code_and_latex_label(self):
        qs = module.parse_questions("## (3p) Q1 $x^2$\n```{r}\n# Q2 not a question\n```\n## (2p) Q2 Clear label")
        self.assertEqual([q["label"] for q in qs], ["", "Clear label"])


if __name__ == "__main__":
    unittest.main()
