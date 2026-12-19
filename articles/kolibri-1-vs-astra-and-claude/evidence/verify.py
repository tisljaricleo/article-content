"""Offline evidence check. Python 3.9+ standard library. Does not run model output."""
import collections
import csv
import hashlib
import io
import json
import re
import statistics
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEST = ROOT/"test"
RESULTS = TEST/"results"
TARGET = {1:364, 2:120, 3:60, 4:60, 5:120}
AREAS = dict(H="Writing", D="Documents", I="Research", L="Reasoning", P="Data", K="Code & SQL")


def require(predicate, label):
    if not predicate:
        raise ValueError(label)


def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode("utf-8")).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True))


def check_manifest():
    # Only listed paths are trusted as benchmark files. Extra files after extraction
    # are ignored (for example .DS_Store and locally generated reports).
    seen=set()
    for line in (ROOT/"SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        signature, name=line.split("  ",1)
        path=(ROOT/name).resolve()
        require(ROOT in path.parents and name not in seen and path.is_file(), "Invalid path "+name)
        require(digest(path.read_bytes())==signature,"Digest mismatch: "+name)
        seen.add(name)
    require({"verify.py","observations.jsonl","summary.csv","index.html"}.issubset(seen),"Incomplete manifest")
    for f in TEST.rglob("*"):
        if f.is_file() and f.suffix in (".json",".py",".tsv"):
            require(f.relative_to(ROOT).as_posix() in seen,"Unlisted data or script "+f.name)
    return len(seen)


def same_json(text, expected, strict):
    def unique(pairs):
        if len(dict(pairs))!=len(pairs):
            raise ValueError("Duplicate key")
        return dict(pairs)
    def eq(x,y,field=None):
        if isinstance(y,dict):
            return type(x) is dict and x.keys()==y.keys() and all(eq(x[k],v,k) for k,v in y.items())
        if isinstance(y,list):
            return type(x) is list and len(x)==len(y) and all(eq(v,w,field) for v,w in zip(x,y))
        if type(x) is type(y):
            return x==y
        if type(x) not in (float,int) or type(y) not in (float,int):
            return False
        fractional=(field or "").endswith("_pct") or field in (
            "sirovo","standard","razlika_pb","medijan","razlike","zbroj")
        return (not strict or fractional) and x==y
    if isinstance(expected,str):
        return text.strip()==expected
    try:
        return eq(json.loads(text,object_pairs_hook=unique),expected)
    except (ValueError,RecursionError):
        return False


def score(n,row,task,review):
    """Independently replay objective rules and authenticate the saved rubric decisions."""
    label=row["label"]
    text=row["answer"]
    if row["status"]!="OK":
        require(review is None,label+" unexpected review of unfinished answer")
        return (0,None if n==1 else "000","unfinished","No completed response.")
    target=task.get("exact" if n==1 else "expected")
    if target is not None:
        if same_json(text,target,n==5):
            require(review is None,label+" redundant review")
            return (2,None if n==1 else "111","key","Matches the exact target.")
        if n>1:
            block=re.fullmatch(r'\x60{3}(?:json)?\s*(.*?)\s*\x60{3}',text.strip(),re.I|re.S)
            if block and same_json(block.group(1),target,n==5):
                require(review is None,label+" redundant fenced review")
                return (2,"110","fenced","Correct target inside a Markdown fence.")
    require(review is not None and review["task"]==row["task"],label+" missing or mismatched review")
    require(digest(text)==review["sha256" if n==1 else "hash"],label+" review digest")
    if n==1:
        require(review["code"]==row["code"] and review["score"] in (0,1,2),label+" review model")
        return review["score"],None,"review",review["reason"]
    bits=review["bits"]
    require(review["version"]==row["version"] and re.fullmatch("[01]{3}",bits),label+" review version or score")
    return bits[:2].count("1"),bits,"review",review["note"]


def planned(n,models,tasks):
    """Replay deterministic model order and versioning. No provider calls."""
    if n==1:
        label_map={}
        for t in tasks:
            tid=t["task"]
            for code in sorted(models,key=lambda c:digest("20261213/"+tid+"/"+c)):
                label_map["A%03d"%(len(label_map)+1)]=(code,tid)
        version=fingerprint([list(models.values()),tasks,1024,"20261213"])
        return {k:(c,t,None) for k,(c,t) in label_map.items() if c!="M11" or t in ("H1","H2","H3","P1")},version
    seed="round2-20261214" if n!=5 else "round5-20261214"
    selected={c:models[c] for c in ("M06","M01","R01","R02")}
    order=[t["id"] for t in tasks] if n!=5 else [a+str(i) for i in range(1,6)for a in "HDILPK"]
    jobs={}
    for tid in order:
        for c in sorted(selected,key=lambda c:digest(seed+"/"+tid+"/"+c)):
            jobs[("E" if n==5 else "B")+"%03d"%(len(jobs)+1)]=(c,tid)
    version=fingerprint([selected,tasks,jobs,8192,seed] if n==5 else [selected,tasks,1024,seed])
    if n in (2,5):
        return {k:(c,t,None)for k,(c,t)in jobs.items()},version
    use=("M01","M06") if n==3 else ("R01","R02")
    pairs=[(k,c,t) for k,(c,t) in jobs.items() if c in use]
    return {("C" if n==3 else "D")+"%03d"%i:(c,t,k) for i,(k,c,t) in enumerate(pairs,1)},fingerprint([version,pairs,8192])


def records(n):
    models={m["code"]:m for m in read_json(TEST/"models.json")["models"]}
    task_file="tasks.json" if n==1 else "round5_tasks.json" if n==5 else "round2_tasks.json"
    tasks=read_json(TEST/task_file)
    by_id={t["task" if n==1 else "id"]:t for t in tasks}
    schedule,version=planned(n,models,tasks)
    folder=RESULTS if n==1 else RESULTS/("round"+str(n))
    reviews=read_json(folder/("reviewed.json" if n==1 else "reviews.json"))
    files={p.stem:p for p in folder.glob("[A-E][0-9][0-9][0-9].json")}
    if n==1:
        require("A264" not in files,"Duplicate FLUNG pilot")
        files["A264"]=TEST/"flung_p1.json"
    require(len(files)==TARGET[n] and files.keys()==schedule.keys(),"Round %d coverage"%n)
    require(reviews.keys()<=files.keys(),"Unlinked reviews in round %d"%n)
    for label in sorted(files):
        path=files[label]
        d=read_json(path)
        c,tid,prior=schedule[label]
        rule=by_id[tid]
        m=models[c]
        if label=="A264":
            require(d["prompt"]==rule["prompt"] and d["space_revision"]==m["space_revision"],label+" demo")
            d.update(label=label,version=version)
        require((d["label"],d["code"],d["task"],d["model"],d["version"])==
                (label,c,tid,m["id"],version),label+" model, version or task")
        require(d["served"] in (m["id"],m["engine"]),label+" route")
        require(d.get("baseline")==prior,label+" baseline")
        require(datetime.fromisoformat(d["utc"]).utcoffset() is not None and d["ms"]>=0,label+" timing")
        limit=8192 if n>=3 else 1024
        require(d.get("limit",limit)==limit,label+" output limit")
        if n>=3:
            payload={"model":m["id"],"messages":[{"role":"user","content":rule["prompt"]}],"stream":False,
                     "reasoning_effort":"low", ("max_completion_tokens" if c=="R01" else "max_tokens"):limit}
            require(fingerprint(payload)==d["request_hash"],label+" request hash")
        if n==5:
            require(digest(d["answer"])==d["answer_sha256"],label+" answer hash")
            require(re.fullmatch("[0-9a-f]{64}",d["response_sha256"]),label+" invalid response fingerprint")
        require(d["status"] in ("OK","LIMIT","NO RESPONSE"),label+" unresolved")
        require((d["status"]=="LIMIT")== (d["finish"]=="length"),label+" finish reason")
        if d["status"]=="OK":
            require(d["answer"].strip() and d["finish"]=="stop",label+" empty response")
        if c=="M11":
            cost=Decimal(0)
        else:
            require(type(d["inp"])is int and type(d["out"])is int and d["inp"]>=0 and d["out"]>=0,label+" tokens")
            cost=(Decimal(str(m["input_usd_m"]))*d["inp"]+Decimal(str(m["output_usd_m"]))*d["out"])/1000000
        require(abs(cost-Decimal(str(d["usd"])))<Decimal("1e-11"),label+" estimated cost")
        pts,bits,mode,note=score(n,d,rule,reviews.get(label))
        yield dict(id=label,round=n,model=m["name"],code=c,route=m["id"],gateway=m["gateway"],
                   task=tid,area=AREAS[tid[0]],language=rule["lang"],cap=limit,utc=d["utc"],
                   ms=d["ms"],input_tokens=d["inp"],output_tokens=d["out"],usd=format(cost,"f"),
                   status=d["status"],points=pts,checks=bits,grading=mode,note=note,
                   prompt=rule["prompt"],answer=d["answer"],answer_sha256=digest(d["answer"]),
                   raw_file=path.relative_to(ROOT).as_posix(),task_file="test/"+task_file)


def export_text(rows):
    return "".join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n" for r in rows)


def display(row, reader=False):
    """Apply the report's presentation rules without changing source records."""
    if row["status"]!="OK":
        if reader:
            return "No completed reply. See the source file for returned text, if any."
        return "No completed answer."
    answer=row["answer"]
    if "</think>" in answer:
        first=row["round"]==1 and not reader
        prefix="[Additional preamble omitted]" if first else "[Preamble omitted]"
        return prefix+"\n"+answer.rsplit("</think>",1)[1].strip()
    if not reader and row["round"]==1 and len(answer.strip())>1400:
        return "[Long opening omitted]\n"+answer.strip()[-1050:]
    return answer if reader else answer.strip()


def check_reader(rows):
    page=(ROOT/"index.html").read_text(encoding="utf-8")
    parsed=re.search(r'<script type="application/json" id="facts">(.*?)</script>',page,re.S)
    require(parsed is not None,"Reader dataset unavailable")
    data=json.loads(parsed[1])
    require(len(data["rows"])==len(rows),"Reader coverage")
    for saved,item in zip(rows,data["rows"]):
        key=saved["id"]
        expected={k:v for k,v in saved.items() if k!="prompt"}
        expected["answer"]=display(saved,reader=True)
        require(item==expected,key+" reader record")
        rule=data["rules"][str(saved["round"])][saved["task"]]
        require(rule["prompt"]==saved["prompt"],key+" reader prompt")
    for n in TARGET:
        source=next(r["task_file"]for r in rows if r["round"]==n)
        reference={t["task" if n==1 else "id"]:t for t in read_json(ROOT/source)}
        require(reference==data["rules"][str(n)],"Round %d reader rubric"%n)
    print("Offline reader answers, prompts and rubrics checked.")


def summary(rows):
    groups=collections.defaultdict(list)
    for r in rows:
        groups[r["round"],r["code"]].append(r)
    out=io.StringIO()
    w=csv.writer(out,lineterminator="\n")
    w.writerow(["round","model_code","model","output_limit","attempts","finished","cutoffs",
                "points","possible","format_pass","all_pass","completed_median_ms",
                "input_tokens","output_tokens","estimated_usd"])
    for (n,code),group in sorted(groups.items()):
        finished=[r for r in group if r["status"]=="OK"]
        w.writerow([n,code,group[0]["model"],group[0]["cap"],len(group),len(finished),
            sum(r["status"]=="LIMIT" for r in group),sum(r["points"] for r in group),2*len(group),
            sum(r["checks"][2]=="1"for r in group) if n>1 else "",
            sum(r["checks"]=="111"for r in group) if n>1 else "",
            statistics.median(r["ms"]for r in finished) if finished else "",
            sum(r["input_tokens"]for r in group) if code!="M11" else "",
            sum(r["output_tokens"]for r in group),format(sum(Decimal(r["usd"])for r in group),"f")])
    return out.getvalue()


def check_first_round(records_by_id):
    measured={k:v for k,v in records_by_id.items() if v["round"]==1}
    for name in ("measurements.tsv","scores.tsv"):
        seen=set()
        for line in (RESULTS/name).read_text(encoding="utf-8").splitlines():
            parts=line.split("\t")
            key=parts[0]
            if key not in measured:
                require(parts[2]=="" if name=="scores.tsv" else parts[1]=="M11" and not parts[4],
                        key+" populated unsent slot")
                continue
            require(key not in seen,key+" duplicate Round 1 table entry")
            seen.add(key)
            r=measured[key]
            if name=="scores.tsv":
                require(parts[1:3]==[r["task"],str(r["points"])],key+" Round 1 score")
            else:
                want=[r[k] for k in ("code","task","status","ms","input_tokens","output_tokens")]
                require(parts[1:]==["" if v is None else str(v) for v in want],key+" Round 1 usage")
        require(seen==measured.keys(),name+" Round 1 coverage")


def check_table(records_by_id):
    # Cross-check the three round tables and the paired table without double counting.
    check_first_round(records_by_id)
    for n in (2,3,4,5):
        path=RESULTS/("round"+str(n))/("paired.tsv" if n==3 else "scores.tsv")
        with path.open(encoding="utf-8",newline="") as f:
            entries=list(csv.DictReader(f,delimiter="\t"))
        prefixes=("r2_","r3_") if n==3 else ("",)
        labels=set()
        for item in entries:
            for prefix in prefixes:
                label=item[prefix+"label"]
                r=records_by_id[label]
                if prefix=="r2_":
                    require(label.startswith("B"),label+" prior ID")
                else:
                    require(label not in labels,label+" duplicate")
                    labels.add(label)
                require(item["task"]==r["task"] and item["model"]==r["route"],label+" table identity")
                for field,key in [("content","points"),("status","status"),("ms","ms"),("inp","input_tokens"),
                                  ("out","output_tokens")]:
                    require(str(r[key])==item[prefix+field], label+" field "+field)
                require("".join(item[prefix+k]for k in ("c1","c2","fmt"))==r["checks"],label+" flags")
                require(int(item[prefix+"full"])==int(r["checks"]=="111"),label+" full pass")
                require(abs(Decimal(item[prefix+"usd"])-Decimal(r["usd"]))<Decimal("1e-11"),label+" cost")
        covered=(3,4) if n==4 else (n,)
        require(labels=={k for k,v in records_by_id.items() if v["round"] in covered},"table coverage")


def collect():
    rows=[]
    for n in sorted(TARGET):
        part=list(records(n))
        cost=sum(Decimal(r["usd"])for r in part)
        require(cost<=4,"Round %d cost cap"%n)
        print("Round %d: %d records, %d finished, USD %s"%(n,len(part),
              sum(r["status"]=="OK" for r in part),format(cost,"f")))
        rows.extend(part)
    by_id={r["id"]:r for r in rows}
    require(len(by_id)==sum(TARGET.values()),"Nonunique labels")
    new=[read_json(ROOT/r["raw_file"])for r in rows if r["round"]==5]
    require(len({x["request_hash"]for x in new})==TARGET[5],"Duplicate Round 5 request")
    hashes=[x["response_id_sha256"] for x in new if x.get("response_id_sha256")]
    require(all(re.fullmatch("[0-9a-f]{64}",s) for s in hashes),"Invalid response ID hash")
    require(len(set(hashes))==len(hashes),"Repeated Round 5 response ID hash")
    last=None
    for x in new:
        start=datetime.fromisoformat(x["utc"])
        end=datetime.fromisoformat(x["completed_utc"])
        require(start<=end and (last is None or start>=last),x["label"]+" completion order")
        require(x["inp"]<=3072 and x["out"]<=8192,x["label"]+" token guard")
        last=end
    print("Round 5: %d unique requests, %d distinct response ID hashes among %d supplied."%(
          len(new),len(set(hashes)),len(hashes)))
    check_table(by_id)
    return rows


def check_reports(folder,rows,rounds=(1,2,3,4,5)):
    """Inspect the data behind the HTML view and saved Excel values, without opening Excel."""
    import xml.etree.ElementTree as xml
    from zipfile import ZipFile
    by_id={r["id"]:r for r in rows}

    def numeric(value,want,msg):
        require(value not in (None,"") and abs(Decimal(str(value))-Decimal(str(want)))<Decimal("1e-10"),msg)

    def cells(z,n):
        shared=["".join(e.itertext()) for e in xml.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet=xml.fromstring(z.read("xl/worksheets/sheet%d.xml"%n))
        out={}
        for cell in sheet.findall(".//{*}c"):
            v=cell.findtext("{*}v")
            if cell.get("t")=="s":
                v=shared[int(v)]
            if cell.get("t")=="e":
                raise ValueError("Spreadsheet error at "+cell.get("r"))
            out[cell.get("r")]=v
        return out

    for n in rounds:
        tag="Round-%d"%n
        which=(2,3) if n==3 else (3,4) if n==4 else (n,)
        expected={k for k,r in by_id.items() if r["round"] in which and (n!=3 or r["code"] in ("M06","M01"))}
        html=(folder/(("Comparison" if n==1 else tag)+".html")).read_text(encoding="utf-8")
        embedded=json.loads(re.search(r'<script [^>]*application/json[^>]*>(.*?)</script>',html,re.S)[1])
        questions={t["task" if n==1 else "id"]:t for t in embedded["tasks"]}
        require(len(questions)==30,tag+" HTML question count")
        answers=embedded["answers"] if n!=3 else [p[k]for p in embedded["pairs"]for k in ("before","after")]
        require(len(answers)==len(expected) and {x["label"] for x in answers}==expected,tag+" HTML coverage")
        for item in answers:
            key=item["label"]
            row=by_id[key]
            require(item["code"]==row["code"] and item["task"]==row["task"],key+" HTML identity")
            require(questions[row["task"]]["prompt"]==row["prompt"],key+" HTML prompt")
            require(item["answer"]==display(row),key+" HTML response")
            require(item["status"]==row["status"] and item["utc"]==row["utc"],key+" HTML timing or status")
            require((item["inp"],item["out"])==(row["input_tokens"],row["output_tokens"]),key+" HTML usage")
            require(item["score" if n==1 else "content"]==row["points"],key+" HTML grade")
            if n>1:
                require("".join(str(item[k])for k in ("c1","c2","fmt"))==row["checks"],key+" HTML flags")
            numeric(item["usd"],row["usd"],key+" HTML cost")
            numeric(item["ms"],row["ms"],key+" HTML timing")
        with ZipFile(folder/(("Usporedba-LLM" if n==1 else tag)+".xlsx")) as z:
            require(z.testzip() is None,tag+" spreadsheet container")
            scores=cells(z,4 if n==1 else 2 if n==2 else 3)
            ids=set()
            for i in range(8,398 if n==1 else 128):
                key=scores.get("B"+str(i))
                if n==1 and key not in expected:
                    require(scores.get("D"+str(i)) in (None,""),"Unexpected demo grade")
                    continue
                require(key in expected and key not in ids,tag+" Excel ID "+str(key))
                ids.add(key)
                r=by_id[key]
                if n==1:
                    numeric(scores["D"+str(i)],r["points"],key+" combined points")
                    continue
                require(scores["D"+str(i)]==r["task"] and scores["J"+str(i)]==r["status"],key+" Excel task")
                for col,answer in zip("EFGHI",[*r["checks"],r["points"],int(r["checks"]=="111")]):
                    numeric(scores[col+str(i)],answer,key+" Excel check "+col)
                for col,k in zip("KLMN",["ms","input_tokens","output_tokens","usd"]):
                    numeric(scores[col+str(i)],r[k],key+" Excel "+k)
            require(ids==expected,tag+" Excel coverage")
            if n==1:
                stats=cells(z,5)
                for i in range(8,398):
                    key=stats.get("B"+str(i))
                    if key in expected:
                        numeric(stats["F"+str(i)],by_id[key]["ms"],key+" Excel elapsed")
                        numeric(stats["I"+str(i)],by_id[key]["usd"],key+" Excel cost")
            else:
                overview=cells(z,1)
                total=sum(Decimal(x["usd"])for x in rows if x["round"]==n)
                numeric(overview["D34"],total,tag+" round budget")
        print(tag+" HTML and Excel checked.")


def main():
    if sys.argv[1:]==["--local"]:
        collect()
        print("Local database verified without a distribution manifest.")
        return
    if len(sys.argv)!=1:
        raise ValueError("Run python3 -B verify.py inside the extracted folder.")
    n=check_manifest()
    print("Verified %d listed file digests."%n)
    rows=collect()
    check_reports(ROOT/"reports",rows)
    check_reader(rows)
    require((ROOT/"observations.jsonl").read_text(encoding="utf-8")==export_text(rows),"Observation export")
    require((ROOT/"summary.csv").read_text(encoding="utf-8")==summary(rows),"Summary mismatch")
    print("PASS. Checked %d unique records including four unmetered FLUNG demonstrations."%len(rows))
    print("This checks consistency and calculations. It cannot certify provider billing or subjective decisions.")


if __name__=="__main__":
    try:
        main()
    except (KeyError,ValueError,TypeError,OSError) as exc:
        sys.exit("FAIL. "+str(exc))
