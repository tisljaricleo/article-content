"""Compare four models at 8,192 tokens using cached Round 3 and Round 4 answers."""

import argparse
import csv
import json
import re
import statistics
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__:
    from . import round2_report as previous, round4 as run, round3_report as european
else:
    import round2_report as previous
    import round4 as run
    import round3_report as european


def reviews():
    path = run.OUT / "reviews.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def grade(d, notes):
    """Use the original exact-answer checker and preserve independent format marks."""
    automatic = previous.grade(d, {})
    if automatic:
        return automatic
    item = notes.get(d["label"])
    if item is None:
        return None
    if (d["status"] != "OK" or item["version"] != run.VERSION or item["task"] != d["task"]
            or item["hash"] != run.base.digest(d["answer"])
            or not re.fullmatch("[01]{3}", item["bits"])):
        raise ValueError("Invalid or stale review at " + d["label"])
    return item["bits"], item["note"]


def record(mapping):
    rows, notes = run.load(), reviews()
    for number, decision in mapping.items():
        label = f"D{int(number):03d}"
        row = rows[label]
        if grade(row, notes) or row["status"] != "OK":
            raise ValueError("Not awaiting review: " + label)
        bits, note = decision[:3], decision[3:].strip()
        if bits != "111" and not note:
            raise ValueError("Please explain the score at " + label)
        notes[label] = dict(version=run.VERSION, task=row["task"],
                            hash=run.base.digest(row["answer"]), bits=bits,
                            note=note or "Both content checks and the format rule pass.")
        grade(row, notes)
    run.base.write_json(run.OUT / "reviews.json", dict(sorted(notes.items())))


def inspect():
    rows, notes = run.load(), reviews()
    pending = 0
    for label, d in rows.items():
        if d["status"] == "OK" and grade(d, notes) is None:
            pending += 1
            words = sum(bool(re.search(r'\w',w)) for w in d["answer"].split())
            lines = sum(bool(l.strip()) for l in d["answer"].splitlines())
            print(label,d["task"],words,"words",lines,"lines")
            text = previous.display(d)
            print(text if len(text) <= 2050 else text[:240] + " […] " + text[-1450:])
    done = sum(d["status"] in run.FINAL for d in rows.values())
    print(f"Graded {done-pending}/{done} saved. Waiting for review: {pending}.")
    run.status(rows)


def data():
    tasks = [dict(t, area=previous.AREAS[i//5]) for i,t in enumerate(run.TASKS)]
    answers, models = [], []
    for source, scorer, get_reviews, number in [(run, grade, reviews, 4),
            (run.european, european.grade, european.reviews, 3)]:
        rows, notes = source.load(), get_reviews()
        if set(rows) != set(source.JOBS):
            raise SystemExit(f"Incomplete Round {number}.")
        for label, d in rows.items():
            marked = scorer(d, notes)
            if d["status"] not in run.FINAL or not marked:
                raise SystemExit("Resolve or review " + label + " before publishing.")
            q = source.payload(d["code"],d["task"])
            if (d["limit"] != 8192 or q.get("max_tokens", q.get("max_completion_tokens")) != 8192
                    or q["reasoning_effort"] != "low" or
                    q["messages"] != [{"role":"user","content":run.BY_ID[d["task"]]["prompt"]}]):
                raise ValueError("Mismatched prompt or settings at " + label)
            bits, note = marked
            c1, c2, fmt = map(int,bits)
            fields = "label code task model served status utc ms inp out usd limit".split()
            answers.append(dict({f:d[f] for f in fields}, source=number,
                answer=previous.display(d), c1=c1, c2=c2, fmt=fmt, content=c1+c2,
                full=int(bits=="111"), note=note))
        for code, m in source.MODELS.items():
            group = [a for a in answers if a["code"]==code]
            if len(group)!=30 or {a["task"] for a in group}!=set(run.BY_ID):
                raise ValueError("Check question coverage for " + code)
            models.append(dict(code=code, name=m["name"], route=m["id"], ref=(number==4),
                source=number, price_source=m["price_source"], **european.metrics(group),
                p90=sorted(a["ms"] for a in group)[26],
                input_rate=m["input_usd_m"], output_rate=m["output_usd_m"]))
    if len(answers)!=120 or len({a["code"] for a in answers})!=4:
        raise ValueError("Expected four distinct models with 30 attempts per model.")
    models.sort(key=lambda m: (-m["points"],-m["full"],-m["fmt"],m["usd"]))
    date = max(datetime.fromisoformat(a["utc"]).astimezone(ZoneInfo("Europe/Zagreb")).date()
               for a in answers).isoformat()
    return dict(models=models, answers=answers, tasks=tasks, date=date, areas=previous.AREAS,
                cap=run.CAP, limit=run.LIMIT, total=sum(m["usd"] for m in models),
                fresh=sum(m["usd"] for m in models if m["source"]==4))


def build(path):
    ds = data()
    if path.suffix.lower() != ".html":
        raise ValueError("Please use a .html output file.")
    template = (run.api.BASE / "round4_template.html").read_text(encoding="utf-8")
    raw = json.dumps(ds, ensure_ascii=False, separators=(",",":"), allow_nan=False)
    safe = raw.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    assert template.count("DATA_GOES_HERE") == 1
    path.write_text(template.replace("DATA_GOES_HERE",safe),encoding="utf-8")
    with (run.OUT / "scores.tsv").open("w",encoding="utf-8",newline="") as file:
        writer=csv.writer(file,delimiter="\t")
        fields="label source code model limit task status c1 c2 content fmt full ms inp out usd answer note".split()
        writer.writerow(fields)
        for v in ds["answers"]:
            writer.writerow([run.api.clean(v[f]) if isinstance(v[f], str) else v[f] for f in fields])
    print("Verified", len(ds["answers"]), "matched answers. Round 4 USD", round(ds["fresh"],8))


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
