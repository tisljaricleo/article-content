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
    from . import round4 as run
else:
    import round4 as run


class ReferenceLimit(unittest.TestCase):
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
        self.assertEqual(set(run.MODELS), {"R01","R02"})
        self.assertLess(max(run.reserve(k) for k in run.JOBS),run.CAP)
        for old,code,tid in run.PAIRS:
            self.assertEqual(run.base.JOBS[old],(code,tid))
            q=run.payload(code,tid)
            field = "max_completion_tokens" if code == "R01" else "max_tokens"
            self.assertEqual(q[field],8192)
            q[field]=1024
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
            self.assertNotIn("sample-key",(run.OUT/"D001.json").read_text())

    def test_no_resending_and_usage(self):
        def answer(url,q,key,timeout):
            self.assertEqual(url,run.base.GATE)
            self.assertEqual(key,"sample-key")
            self.assertIn(q["model"],[m["id"] for m in run.MODELS.values()])
            return ({"choices":[{"message":{"content":"sample"},"finish_reason":"stop"}],
                     "usage":{"prompt_tokens":2048,"completion_tokens":8192}},q["model"],250)
        with patch.object(run.api,"read_json",side_effect=answer) as req,redirect_stdout(io.StringIO()),patch.object(run, "CAP",25):
            run.send()
            run.send()
            self.assertEqual(req.call_count,60)
            self.assertAlmostEqual(run.status(run.load()),sum(run.reserve(k) for k in run.JOBS))


    def test_guard_reserves_each_complete_call(self):
        def full_call(url,q,key,timeout):
            return ({"choices":[{"message":{"content":"example"},"finish_reason":"stop"}],
                     "usage":{"prompt_tokens":2048,"completion_tokens":8192}},q["model"],100)
        with patch.object(run.api,"read_json",side_effect=full_call) as req,redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit,"spending limit"):
                run.send()
            self.assertEqual(req.call_count, 11)
            self.assertLess(run.status(run.load()),4)
            self.assertGreater(run.status(run.load())+run.reserve("D012"),4)
            with self.assertRaisesRegex(SystemExit,"spending limit"):
                run.send()
            self.assertEqual(req.call_count,11)
