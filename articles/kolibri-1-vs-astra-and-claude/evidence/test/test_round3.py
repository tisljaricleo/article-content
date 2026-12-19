"""Offline checks for matched requests, persistence and spending safeguards."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

if __package__:
    from . import round3 as run
    from . import round3_report as report
else:
    import round3 as run
    import round3_report as report


class HigherLimit(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        for p in (patch.object(run, "OUT", Path(temp.name)),
                  patch.dict(os.environ, {"OPPER_API_KEY":"sample-key"}, clear=True),
                  patch.object(run, "verify_baseline"), patch.object(run.base, "catalog"),
                  patch.object(run.time, "sleep")):
            p.start()
            self.addCleanup(p.stop)

    def test_only_the_limit_changes(self):
        self.assertEqual(len({(m,t) for _,m,t in run.PAIRS}), 60)
        self.assertEqual(set(run.MODELS), {"M01","M06"})
        self.assertLess(sum(run.reserve(k) for k in run.JOBS),run.CAP)
        for old,code,tid in run.PAIRS:
            self.assertEqual(run.base.JOBS[old],(code,tid))
            q=run.payload(code,tid)
            self.assertEqual(q["max_tokens"],8192)
            q["max_tokens"]=1024
            self.assertEqual(q,run.api.request_body(run.base.MODELS[code],run.base.BY_ID[tid]))

    def test_refuses_excess(self):
        with patch.object(run, "CAP",0.00001), patch.object(run.api,"read_json") as req:
            with self.assertRaisesRegex(SystemExit,"spending limit"),redirect_stdout(io.StringIO()):
                run.send()
            req.assert_not_called()

    def test_one_credit_error_stops_everything(self):
        error=HTTPError(run.base.GATE,402,"Payment required",{},io.BytesIO(b""))
        with patch.object(run.api,"read_json",side_effect=error) as req,redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit,"CREDIT STOP"):
                run.send()
            with self.assertRaisesRegex(SystemExit,"No automatic retries"):
                run.send()
            self.assertEqual(req.call_count,1)
            self.assertNotIn("sample-key",(run.OUT/"C001.json").read_text())

    def test_no_resending_and_usage(self):
        def answer(url,q,key,timeout):
            self.assertEqual(url,run.base.GATE)
            self.assertEqual(key,"sample-key")
            self.assertIn(q["model"],[m["id"] for m in run.MODELS.values()])
            return ({"choices":[{"message":{"content":"sample"},"finish_reason":"stop"}],
                     "usage":{"prompt_tokens":2048,"completion_tokens":8192}},q["model"],250)
        with patch.object(run.api,"read_json",side_effect=answer) as req,redirect_stdout(io.StringIO()):
            run.send()
            run.send()
            self.assertEqual(req.call_count,60)
            self.assertAlmostEqual(run.status(run.load()),sum(run.reserve(k) for k in run.JOBS))


class PairedScoring(unittest.TestCase):
    def test_count_recoveries_and_compare_same_completed_items(self):
        def rated(status, content, ms, out):
            return dict(task="L1", status=status, content=content, fmt=0, full=0,
                        ms=ms, inp=100, out=out, usd=0.01)
        result = report.compare([
            dict(before=rated("LIMIT",0,1800,1024), after=rated("OK",2,2700,1500)),
            dict(before=rated("OK",2,1100,600), after=rated("OK",1,1200,1024)),
            dict(before=rated("OK",1,1500,500), after=rated("OK",1,1000,400)),
        ])
        self.assertEqual((result["up"], result["down"], result["same"]), (1,1,1))
        self.assertEqual(result["recovered"]["points"], 2)
        self.assertEqual(result["recovered"]["full"], 0)
        self.assertEqual(result["after"]["over"], 1)
        self.assertEqual(result["common_before"]["median"], 1300)
        self.assertEqual(result["common_after"]["median"], 1100)
        self.assertEqual(result["after"]["median"], 1200)
        self.assertEqual(result["after"]["areas"], [0,0,0,4,0,0])
        self.assertAlmostEqual(result["after"]["usd"], 0.03)

    def test_reviews_bound_to_answer_task_and_version(self):
        d = dict(task="I1", status="OK", label="sample", answer="Example")
        review = dict(hash=run.base.digest(d["answer"]), task=d["task"],
                      version=run.VERSION, bits="110", note="Format check failed.")
        self.assertEqual(report.grade(d, {"sample":review})[0],"110")
        for field in ("hash", "task", "version", "bits"):
            with self.assertRaises(ValueError):
                report.grade(d, {"sample":dict(review, **{field:"invalid"})})
        self.assertIsNone(report.grade(d, {}))
        self.assertEqual(report.grade(dict(d, status="LIMIT"), {})[0],"000")
