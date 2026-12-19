"""Score and report the second round offline. Never executes generated code."""

import argparse
import csv
import json
import re
import statistics
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__:
    from . import round2 as run
else:
    import round2 as run

AREAS = ["Writing", "Documents", "Research", "Reasoning", "Data", "Code & SQL"]


def reviews():
    path = run.OUT / "reviews.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def display(d):
    if d["status"] != "OK":
        return "No completed answer."
    s = d["answer"].strip()
    if "</think>" in s:
        return "[Preamble omitted]\n" + s.rsplit("</think>", 1)[-1].strip()
    return s


def grade(d, notes):
    """Return two content bits and one independent presentation bit."""
    if d["status"] not in run.FINAL:
        return None
    if d["status"] != "OK":
        return "000", "Output cap reached." if d["status"] == "LIMIT" else "No usable answer."
    target = run.BY_ID[d["task"]]
    text = d["answer"].strip()
    if "expected" in target:
        expected = target["expected"]
        if run.api.exact_match(text, expected):
            return "111", "Matches the answer key and the requested JSON structure."
        block = re.fullmatch(r'\x60{3}(?:json)?\s*(.*?)\s*\x60{3}', text, re.I | re.S)
        if block and run.api.exact_match(block.group(1), expected):
            return "110", "All values match. A Markdown code block prevents direct JSON parsing."
    item = notes.get(d["label"])
    if item is None:
        return None
    if (item["hash"] != run.digest(d["answer"]) or item["task"] != d["task"]
            or item["version"] != run.VERSION or not re.fullmatch("[01]{3}", item["bits"])):
        raise ValueError("Review mismatch at " + d["label"])
    return item["bits"], item["note"]


def record(mapping):
    rows, notes = run.load(), reviews()
    for number, decision in mapping.items():
        label = f"B{int(number):03d}"
        row = rows[label]
        if grade(row, notes) or row["status"] != "OK":
            raise ValueError("Not awaiting review: " + label)
        bits, reason = decision[:3], decision[3:].strip()
        if bits != "111" and not reason:
            raise ValueError("Missing explanation for " + label)
        notes[label] = dict(version=run.VERSION, task=row["task"], hash=run.digest(row["answer"]),
                            bits=bits, note=reason or "Both substantive checks and the format rule pass.")
        grade(row, notes)
    run.write_json(run.OUT / "reviews.json", dict(sorted(notes.items())))


def inspect():
    rows, notes = run.load(), reviews()
    pending = 0
    for label, d in rows.items():
        if d["status"] == "OK" and not grade(d, notes):
            pending += 1
            s = display(d)
            words = len([w for w in d["answer"].split() if re.search(r'\w', w)])
            lines = sum(bool(l.strip()) for l in d["answer"].splitlines())
            print(label, d["task"], words, "words,", lines, "lines")
            print(s if len(s) <= 1550 else s[:180] + " … " + s[-1120:])
    done = sum(d["status"] in run.FINAL for d in rows.values())
    print(f"Graded {done-pending}/{done} attempts. Awaiting {pending}.")
    print("USD", round(sum(d.get("usd") or 0 for d in rows.values()), 6),
          "cutoffs", [k for k,d in rows.items() if d["status"] == "LIMIT"],
          "unresolved", [(k,d["status"]) for k,d in rows.items() if d["status"] not in run.FINAL])


def data():
    rows, notes = run.load(), reviews()
    if set(rows) != set(run.JOBS):
        raise SystemExit("Missing requests. Use --inspect to review progress.")
    answers = []
    tasks = [dict(t, area=AREAS[i//5]) for i,t in enumerate(run.TASKS)]
    for k, d in rows.items():
        result = grade(d, notes)
        if not result:
            raise SystemExit("Review " + k + " before publishing.")
        bits, note = result
        c1, c2, fmt = map(int, bits)
        answers.append(dict(d, answer=display(d), c1=c1, c2=c2, fmt=fmt, content=c1+c2,
                            full=int(bits=="111"), note=note))
    models = []
    for code, m in run.MODELS.items():
        a = [v for v in answers if v["code"] == code]
        ms = [v["ms"] for v in a if v["status"]=="OK"]
        models.append(dict(code=code, name=m["name"], route=m["id"], ref=code.startswith("R"),
            points=sum(v["content"] for v in a), fmt=sum(v["fmt"] for v in a),
            full=sum(v["full"] for v in a), complete=len(ms),
            correct=sum(v["content"]==2 for v in a),
            areas=[sum(v["content"] for v in a if v["task"].startswith(ch)) for ch in "HDILPK"],
            usd=sum(v["usd"] for v in a), median=statistics.median(ms) if ms else None,
            p90=sorted(v["ms"] for v in a)[26], inp=sum(v["inp"] for v in a),
            out=sum(v["out"] for v in a), input_rate=m["input_usd_m"], output_rate=m["output_usd_m"]))
    models.sort(key=lambda m: (-m["points"],-m["full"],-m["fmt"],m["usd"]))
    date = min(datetime.fromisoformat(v["utc"]).astimezone(ZoneInfo("Europe/Zagreb")).date()
               for v in answers).isoformat()
    return dict(models=models, answers=answers, tasks=tasks, date=date, areas=AREAS,
                cap=run.CAP, total=sum(m["usd"] for m in models))


def build(path):
    ds = data()
    if path.suffix.lower() != ".html":
        raise ValueError("Please use a .html output file.")
    template = (run.api.BASE / "round2_template.html").read_text(encoding="utf-8")
    raw = json.dumps(ds, ensure_ascii=False, separators=(",",":"), allow_nan=False)
    safe = raw.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    assert template.count("DATA_GOES_HERE") == 1
    path.write_text(template.replace("DATA_GOES_HERE",safe),encoding="utf-8")
    with (run.OUT / "scores.tsv").open("w",encoding="utf-8",newline="") as file:
        writer=csv.writer(file,delimiter="\t")
        fields="label code model task status c1 c2 content fmt full ms inp out usd answer note".split()
        writer.writerow(fields)
        for v in ds["answers"]:
            writer.writerow([run.api.clean(v[f]) if isinstance(v[f], str) else v[f] for f in fields])
    print("Verified", len(ds["answers"]), "graded attempts. Total USD", round(ds["total"],7))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--inspect", action="store_true", help="List answers awaiting review by ID.")
    action.add_argument("--html", type=Path, help="Write a complete offline report.")
    opts = parser.parse_args()
    if opts.inspect:
        inspect()
    else:
        build(opts.html)
