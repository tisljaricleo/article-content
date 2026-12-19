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
    from . import round5 as run
    from . import round5_report as grading
else:
    import round5 as run
    import round5_report as grading


class ChallengeRun(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        for p in (patch.object(run, "OUT", Path(temp.name)),
                  patch.dict(os.environ, {"OPPER_API_KEY":"sample-key"}, clear=True),
                  patch.object(run.base, "catalog"),
                  patch.object(run.time, "sleep")):
            p.start()
            self.addCleanup(p.stop)

    def test_design(self):
        run.check_design()
        self.assertEqual(len(set(run.JOBS.values())),120)
        for code,tid in run.JOBS.values():
            body=run.payload(code,tid)
            self.assertEqual(body["max_completion_tokens" if code=="R01" else "max_tokens"],8192)
            self.assertEqual(body["reasoning_effort"],"low")
            self.assertEqual(len(body["messages"]),1)
            self.assertEqual(body["messages"][0]["content"],run.BY_ID[tid]["prompt"])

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
            self.assertNotIn("sample-key",(run.OUT/"E001.json").read_text())


    def test_budget_guard_and_resume(self):
        def reply(url,q,key,timeout):
            return ({"id":"example","choices":[{"message":{"content":"test"},"finish_reason":"stop"}],
                     "usage":{"prompt_tokens":3072,"completion_tokens":8192}},q["model"],250)
        with patch.object(run.api,"read_json",side_effect=reply) as req,redirect_stdout(io.StringIO()):
            for i in range(2):
                with self.assertRaisesRegex(SystemExit,"spending limit"):
                    run.send()
                rows=run.load()
                self.assertEqual(req.call_count,len(rows))
                self.assertLessEqual(run.status(rows),4)
                self.assertGreater(run.status(rows)+run.reserve(list(run.JOBS)[len(rows)]),4)
            with patch.object(run,"CAP",30):
                run.send()
                run.send()
                self.assertEqual(req.call_count,120)


class KeyChecks(unittest.TestCase):
    def test_challenge_json_types_and_markup(self):
        import json
        for t in run.TASKS:
            if "expected" not in t:
                continue
            answer=json.dumps(t["expected"],ensure_ascii=False)
            row=dict(task=t["id"],status="OK",label="sample",answer=answer)
            self.assertEqual(grading.grade(row,{})[0],"111")
            self.assertEqual(grading.grade(dict(row,answer="```json\n"+answer+"\n```"),{})[0],"110")
            self.assertEqual(grading.grade(dict(row,status="LIMIT"),{})[0],"000")
        self.assertFalse(grading.exact('{"n":1.0}',{"n":1}))
        self.assertFalse(grading.exact('{"n":true}',{"n":1}))
        self.assertFalse(grading.exact('{"n":1,"n":1}',{"n":1}))
        self.assertTrue(grading.exact('{"mikro_pct":10.00}',{"mikro_pct":10}))

    def test_reject_stale_rubric(self):
        row=dict(task="H1",status="OK",label="sample",answer="example")
        review=dict(task="H1",bits="101",note="test",hash=run.base.digest("example"),version=run.VERSION)
        self.assertEqual(grading.grade(row,{"sample":review})[0],"101")
        with self.assertRaises(ValueError):
            grading.grade(dict(row,answer="changed"),{"sample":review})

    def test_enumeration(self):
        import itertools as it
        from math import comb
        from fractions import Fraction as F
        keys={x['id']:x.get('expected')for x in run.TASKS}
        a=[]
        for p in it.permutations("ABCDEFG"):
         A,B,C,D,E,X,G=[p.index(c)+1 for c in "ABCDEFG"]
         if X==A+2 and abs(B-C)==1 and E>B and D%2 and min(D,E)<G<max(D,E):
          a.append("".join(p))
        self.assertEqual(keys["L1"],dict(broj=len(a),po_D=[sum(p[i]=='D' for p in a)for i in (0,2,4,6)],prvi=min(a),zadnji=max(a)))
        w=[F(i*comb(r,2)*b,comb(r+b,3))for i,(r,b) in zip((2,3,1),[(5,3),(4,5),(3,4)])]
        p=[x/sum(w) for x in w]
        red=sum(x*F(r-2,r+b-3)for x,(r,b) in zip(p,[(5,3),(4,5),(3,4)]))
        self.assertEqual(keys['L3'],dict(nakon_tri=list(map(str,p)),crvena4=str(red),A_nakon4=str(p[0]*F(3,5)/red)))
        items=[(0,3,8),(1,4,10),(3,5,7),(4,6,8),(5,8,11),(6,9,11),(7,10,12),(9,11,7),(10,13,13),(11,14,11)]
        opts=[]
        for k in range(1,5):
         for ids in it.combinations(range(len(items)),k):
          if any(items[j][0]<items[i][1] for i,j in zip(ids,ids[1:])):continue
          n=sum(items[j][0]==items[i][1]for i,j in zip(ids,ids[1:]))
          if n>1:continue
          name=''.join(chr(65+i)for i in ids)
          opts.append((sum(items[i][2] for i in ids)-2*n,items[ids[-1]][1],name,n))
        score=max(o[0]for o in opts)
        best=[x for x in opts if x[0]==score]
        self.assertEqual(keys['L5'],dict(score=score,count=len(best),schedules=sorted(x[2]for x in best),pick=min(best)[2],no_waiver=max(o[0] for o in opts if o[3]==0)))
        legs=[
        ("A","S","X",0,13,7,"u"),("B","S","Y",4,16,5,"v"),("C","S","X",8,18,4,"v"),("D","X","Z",17,27,6,"u"),("E","X","Z",22,31,5,"v"),("F","Y","Z",21,32,4,"u"),("G","Y","T",22,52,9,"v"),("H","Z","T",32,43,3,"u"),("I","Z","T",36,48,4,"v"),("J","X","T",25,50,9,"u"),("K","Z","T",37,47,6,"u"),("L","S","T",1,54,12,"v")]
        options=[]
        for n in range(1,4):
         for route in it.permutations(legs,n):
          if route[0][1]!="S" or route[-1][2]!="T" or route[-1][4]>52:continue
          transfers=list(zip(route,route[1:]))
          if not all(i[2]==j[1] and j[3]-i[4]>=(4 if i[6]==j[6] else 6)for i,j in transfers):continue
          cost=sum(i[5]for i in route)-sum(2 for i,j in transfers if i[6]==j[6])
          options.append((cost,route[-1][4],''.join(i[0]for i in route)))
        def triple(item):return [item[2],item[0],item[1]]
        front=[triple(x)for x in sorted(options) if not any(a<=x[0] and b<=x[1] and (a,b)!=x[:2] for a,b,_ in options)]
        self.assertEqual(keys["L2"], dict(broj=len(options),fronta=front,bez_E=triple(min(x for x in options if "E" not in x[2]))))
        jobs=[("A",0,6,1),("B",2,3,2),("C",2,5,2),("D",6,2,3),("E",9,4,3),("F",13,3,3),("G",22,2,4)]
        clock=0
        r=[]
        while jobs:
         if 8<=clock<11 or 19<=clock<22:
          clock=11 if clock<11 else 22
         ready=[j for j in jobs if j[1]<=clock]
         if not ready:clock+=1;continue
         task=min(ready,key=lambda j:(-j[3],j[1],j[0]))
         k,start,dur,level=task
         jobs.remove(task)
         begin=clock
         for _ in range(dur):
          if clock==8:clock=11
          if clock==19:clock=22
          clock+=1
         r.append((k,begin,clock,begin-start))
        self.assertEqual(keys["L4"],dict(red="".join(x[0]for x in r),kraj=[x[2]for x in sorted(r)],cekanje=sum(x[3]for x in r),najduze=max(r,key=lambda x:x[3])[0]))
        from fractions import Fraction as F
        # Rows actual A,B,C, columns predicted A,B,C.
        matrix=[[18,2,1],[4,9,2],[3,1,5]]
        # Correction: two C labelled as A with predicted A.
        matrix[0][0]-=2
        matrix[2][0]+=2
        r=[sum(row)for row in matrix]; c=list(map(sum,zip(*matrix)))
        f=[F(2*matrix[i][i],r[i]+c[i])for i in range(3)]
        pct=lambda q: round(100*float(q),2)
        self.assertEqual(keys["P3"],dict(stvarni=r,F1=list(map(str,f)),makro_pct=pct(sum(f)/3),mikro_pct=pct(F(sum(matrix[i][i] for i in range(3)),sum(r))),ponderirani_pct=pct(sum(x*n for x,n in zip(f,r))/sum(r))))
        pairs=[(0,13),(9,24),(33,45),(43,58),(75,103),(107,129)]
        pairs2=[(-5,4),(15,21),(21,36),(41,48),(54,61),(80,92),(100,112)]
        def secs(pairs):return {i for a,b in pairs for i in range(a,b) if 0<=i<120}
        a=secs(pairs); b=secs(pairs2); both=a&b
        starts=sorted(t for t in both if t-1 not in both)
        ends=sorted(t+1 for t in both if t+1 not in both)
        longest=list(max(zip(starts,ends),key=lambda x:x[1]-x[0]))
        self.assertEqual(keys["P5"],dict(A=len(a),B=len(b),both_down=len(both),one_down=len(a^b),both_up=120-len(a|b),episodes=len(starts),longest=longest))

    def test_data_and_thresholds(self):
        from fractions import Fraction as F
        keys={x['id']:x.get('expected')for x in run.TASKS}
        p=[(499,501,501),(200,700),(1001,99)]
        discounts={}
        for names,values in zip(("abc","eh","fg"),p):
            gross=sum(values)
            rate=101 if gross>=1000 else 0
            cents=[x*rate//gross for x in values]
            for i in sorted(range(len(values)),key=lambda i:(-(values[i]*rate%gross),names[i]))[:rate-sum(cents)]:
                cents[i]+=1
            discounts.update(zip(names,cents))
        self.assertEqual(discounts,keys["P1"]["popust"])
        amounts=dict(a=499,b=501,c=501,e=200,f=1001,g=99,h=700)
        net={name:sum(amounts[k]-discounts[k]for k in ids)for name,ids in zip("ABC",("ah","bg","cef"))}
        self.assertEqual(keys["P1"],dict(bruto=dict(zip("XYZ",map(sum,p))),popust=discounts,neto=net,ukupno=sum(net.values())))
        def diff(i):
            return i*(F(28,40)-F(36,64))+(100-i)*(F(54,60)-F(35,36))
        self.assertEqual(keys["I2"]["prag"],next(i for i in range(101) if diff(i)>0))
        self.assertEqual(keys["I2"]["razlika_pb"],round(float(diff(60)),2))
        values=[(0,5),(4,None),(9,3),(12,6)],[(1,4),(6,7),(11,0),(17,2)]
        def val(records,t):
            pairs=[v for time,v in records if 0<=t-time<5]
            return pairs[-1] if pairs else None
        series=[]
        for minute in [0,1,4,5,8,9,11,12,15,16,17,18]:
            x,y=[val(records,minute) for records in values]
            series.append(None if None in (x,y) else x-y)
        self.assertEqual(keys["P2"]["razlike"],series)
        import sqlite3
        # Fixed read-only reference query, never model output.
        stmt="WITH e(id,g,d,v) AS (VALUES\n (1,'a',1,4),(2,'a',1,6),(3,'a',2,NULL),(4,'a',4,3),(5,'a',4,-2),\n (6,'b',1,7),(7,'b',3,2),(8,'b',3,NULL),(9,'b',4,5)\n),\nq AS (\n SELECT id,d,g,\n  SUM(v) OVER (PARTITION BY g ORDER BY d GROUPS BETWEEN 1 PRECEDING AND CURRENT ROW EXCLUDE CURRENT ROW) AS s,\n  LAG(v,1,-9) OVER (PARTITION BY g ORDER BY d,id) AS p,\n  COUNT(v) OVER (PARTITION BY g ORDER BY d RANGE BETWEEN 1 PRECEDING AND CURRENT ROW) AS c\n FROM e\n),\nz AS (\n SELECT *,DENSE_RANK() OVER (PARTITION BY g ORDER BY s DESC NULLS LAST) AS r\n FROM q WHERE id NOT IN (2,7)\n)\nSELECT id,s,p,c,r FROM z ORDER BY id;"
        self.assertTrue(run.BY_ID["K4"]["prompt"].endswith(stmt))
        self.assertEqual(keys['K4'],[list(row)for row in sqlite3.connect(":memory:").execute(stmt)])
