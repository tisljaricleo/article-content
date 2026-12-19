"""Offline tests for the second round, including credit failures."""
import io
import itertools
import os
import tempfile
import unittest
from fractions import Fraction
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

if __package__:
    from . import round2 as run
else:
    import round2 as run


class RoundTwo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for p in (patch.object(run, "OUT", Path(tmp.name)),
                  patch.dict(os.environ, {"OPPER_API_KEY": "fake-key"}, clear=True),
                  patch.object(run, "catalog"), patch.object(run.time, "sleep")):
            p.start()
            self.addCleanup(p.stop)

    def test_no_call_past_limit(self):
        with patch.object(run, "CAP", .0001), patch.object(run.api, "read_json") as req:
            with self.assertRaisesRegex(SystemExit, "spending limit"), redirect_stdout(io.StringIO()):
                run.send({})
            req.assert_not_called()
            self.assertEqual(run.load(), {})

    def test_credits_pause_and_resume(self):
        err = HTTPError(run.GATE, 402, "Payment required", {}, io.BytesIO(b"insufficient credit"))
        with patch.object(run.api, "read_json", side_effect=err) as req, redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "CREDIT STOP"):
                run.send({})
            with self.assertRaisesRegex(SystemExit, "Unresolved"):
                run.send(run.load())
            self.assertEqual(req.call_count, 1)
            self.assertNotIn("fake-key", (run.OUT / "B001.json").read_text())

    def test_all_routes_and_skip_completed(self):
        def sample(url, q, key):
            self.assertEqual((url, key), (run.GATE, "fake-key"))
            self.assertIn(q["model"], [m["id"] for m in run.MODELS.values()])
            self.assertEqual(q["messages"][0].keys(), {"role", "content"})
            self.assertEqual(q["reasoning_effort"], "low")
            self.assertIn(q["messages"][0]["content"], [t["prompt"] for t in run.TASKS])
            return ({"choices": [{"message": {"content": "OK"}, "finish_reason": "stop"}],
                     "usage": {"prompt_tokens": run.RESERVE, "completion_tokens": run.LIMIT}},
                    q["model"], 50)
        with patch.object(run.api, "read_json", side_effect=sample) as req, redirect_stdout(io.StringIO()):
            run.send({})
            run.send(run.load())
            self.assertEqual(req.call_count, 120)
            self.assertLess(run.report(run.load()), 4)
            self.assertEqual(len(set(run.JOBS.values())), 120)

    def test_order_key(self):
        orders = []
        for p in itertools.permutations("ABCDEF"):
            a, b, c, d, e, f = (p.index(i) for i in "ABCDEF")
            if b == d + 2 and abs(f - c) == 1 and e < d and e < c and a < b:
                orders.append("".join(p))
        self.assertEqual(orders, run.BY_ID["L1"]["expected"])

    def test_transfer_key(self):
        legs = [
            ("A","S","X",0,20,"P",6), ("B","S","Y",5,30,"Q",4),
            ("C","X","Y",26,42,"P",3), ("D","X","T",25,65,"P",3),
            ("E","X","T",28,78,"Q",7), ("F","Y","T",47,70,"P",4),
            ("G","Y","T",48,79,"P",4), ("H","Y","T",39,81,"Q",3),
            ("I","S","T",15,72,"R",10)
        ]
        routes = []
        for n in (1, 2, 3):
            for route in itertools.permutations(legs, n):
                if route[0][1] != "S" or route[-1][2] != "T" or route[-1][4] > 80:
                    continue
                pairs = list(zip(route, route[1:]))
                if all(l[2] == r[1] and r[3]-l[4] >= 6 for l,r in pairs):
                    cost = sum(x[6] for x in route) - 2*sum(l[5] == r[5] for l,r in pairs)
                    routes.append((cost, route[-1][4], [x[0] for x in route]))
        cost, arrival, path = min(routes)
        self.assertEqual(run.BY_ID["L4"]["expected"],
                         dict(put=path, eur=cost, dolazak=f"{8+arrival//60:02d}:{arrival%60:02d}"))

    def test_threshold_key(self):
        sample = [(96,1),(90,0),(85,1),(85,0),(80,1),(77,0),
                  (70,1),(70,1),(65,0),(50,0),(50,1),(42,0)]
        scores = {}
        for k in [85,80,70,50]:
            tp = sum(y for x,y in sample if x>=k)
            fp = sum(1-y for x,y in sample if x>=k)
            fn = sum(y for x,y in sample if x<k)
            scores[k] = (Fraction(2*tp,2*tp+fp+fn),tp,fp,fn)
        k = max(scores, key=lambda i: (scores[i][0],i))
        _,tp,fp,fn = scores[k]
        self.assertEqual(run.BY_ID["P3"]["expected"],
                         dict(prag=k,TP=tp,FP=fp,FN=fn,F1=[str(v[0]) for v in scores.values()]))

    def test_automatic_content_and_format(self):
        if __package__:
            from . import round2_report as b
        else:
            import round2_report as b
        d = dict(task="L3", label="SAMPLE", status="OK", answer='{"A":"3/4","treca":"3/8"}')
        self.assertEqual(b.grade(d, {})[0], "111")
        d["answer"] = "```json\n" + d["answer"] + "\n```"
        self.assertEqual(b.grade(d, {})[0], "110")
        d["status"] = "LIMIT"
        self.assertEqual(b.grade(d, {})[0], "000")
