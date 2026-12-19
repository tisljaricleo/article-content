"""Offline regression checks for the published metrics and answer reader."""

import tempfile
import unittest
from pathlib import Path

if __package__:
    from . import report
else:
    import report


class ReportTests(unittest.TestCase):
    def test_json_formats_are_separate(self):
        target = {"exact": {"x": 5}}
        for answer, expected in (
            ('{"x":5.0}', "exact"),
            ('```json\n{"x":5}\n```', "fenced"),
            ('Here is the result\n```json\n{"x":5}\n```', "other"),
            ('{"x":"5"}', "other"),
            ('{"x":4,"x":5}', "other"),
        ):
            with self.subTest(expected=expected):
                self.assertEqual(
                    report.json_result(dict(status="OK", answer=answer), target), expected
                )
        self.assertEqual(report.json_result(dict(status="LIMIT"), target), "unfinished")
        self.assertIsNone(report.json_result(dict(status="OK"), {"exact": "3/5"}))

    def test_cutoff_counts_for_quality_and_cost_but_not_completed_latency(self):
        ok = dict(status="OK", usd=0.01, ms=120, score=2)
        rows = [ok] * 28 + [dict(ok, ms=250, score=1), dict(ok, ms=7300, score=0, status="LIMIT")]
        s = report.summarize(rows)
        self.assertEqual((s["full"], s["partial"], s["zero"], s["points"]), (28, 1, 1, 57))
        self.assertEqual((s["ok"], s["median"], s["limit"]), (29, 120, 1))
        self.assertAlmostEqual(s["cost"], 0.3)
        self.assertEqual(s["score"], 95)
        self.assertIsNone(report.summarize(rows[:29])["score"])
        self.assertIsNone(report.summarize([dict(ok, status="LIMIT", score=0)])["median"])

    def test_model_text_cannot_close_the_embedded_data_block(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "results.html"
            report.render({"answer": "</script><script>alert(42)</script>"}, path)
            html = path.read_text()
            self.assertNotIn("<script>alert(42)</script>", html)
            self.assertIn(r"\u003c/script\u003e", html)
