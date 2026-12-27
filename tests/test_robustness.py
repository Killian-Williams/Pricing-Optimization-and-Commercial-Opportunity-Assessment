import unittest
import robustness as rb


class RobustnessTests(unittest.TestCase):
    def test_missing_is_not_zero(self):
        self.assertIsNone(rb.summary({"a": None})["captured_gbp"])
        self.assertEqual(rb.summary({"a": None, "b": 0}),
                         dict(reviews=2, measurable=1, captured_gbp=0))

    def test_replay(self):
        rows = rb.frontier(*rb.inputs())
        self.assertEqual(len(rows), len(rb.CAPS) * 18)
        pooled = [r for r in rows if r["cap"] == 5 and r["period"] == "All"]
        self.assertEqual([r["captured_gbp"] for r in pooled], [599.65, 549.05, 341.31])
