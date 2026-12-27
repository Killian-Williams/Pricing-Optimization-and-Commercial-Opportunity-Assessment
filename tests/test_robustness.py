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

    def test_decisions(self):
        data = rb.build()
        stress = data["stress"]
        self.assertEqual(stress["omissions"][0]["lead"], 50.60)
        self.assertEqual(min(x["lead"] for x in stress["omissions"]), 15.60)
        self.assertEqual(sum(r["lead"] > 0 for r in data["matched"]), 1)
        full = [r for r in data["economics"] if r["percent"] == 100]
        self.assertEqual([r["added"] for r in full], [25, 0, 10, 0, 4, 6])
        self.assertEqual([r["gap"] for r in full], [599.65, 50.6, 19.22, 0, 19.20, 0.02])
        self.assertIsNone(full[1]["ceiling"])
        self.assertAlmostEqual(full[2]["ceiling"], 1.922)
