"""Review and compare the two output caps using saved data only."""

import argparse
import csv
import json
import re
import statistics
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__:
    from . import round2_report as previous, round3 as run
else:
    import round2_report as previous
    import round3 as run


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
        label = f"C{int(number):03d}"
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


def metrics(answers):
    completed = [x for x in answers if x["status"] == "OK"]
    def median(group):
        return statistics.median(x["ms"] for x in group) if group else None
    return dict(
        n=len(answers), complete=len(completed), limit=sum(x["status"]=="LIMIT" for x in answers),
        points=sum(x["content"] for x in answers), correct=sum(x["content"]==2 for x in answers),
        full=sum(x["full"] for x in answers), fmt=sum(x["fmt"] for x in answers),
        median=median(completed), median_all=median(answers),
        inp=sum(x["inp"] for x in answers), out=sum(x["out"] for x in answers),
        over=sum(x["out"]>run.base.LIMIT for x in answers),
        usd=sum(x["usd"] for x in answers),
        areas=[sum(x["content"] for x in answers if x["task"].startswith(g)) for g in "HDILPK"],
    )


def compare(pairs):
    stopped = [p for p in pairs if p["before"]["status"]=="LIMIT"]
    both = [p for p in pairs if p["before"]["status"]==p["after"]["status"]=="OK"]
    gains = [p["after"]["content"]-p["before"]["content"] for p in pairs]
    return dict(
        before=metrics([p["before"] for p in pairs]), after=metrics([p["after"] for p in pairs]),
        recovered=metrics([p["after"] for p in stopped]),
        common_before=metrics([p["before"] for p in both]),
        common_after=metrics([p["after"] for p in both]),
        up=sum(v>0 for v in gains), down=sum(v<0 for v in gains), same=gains.count(0),
        new_limits=sum(p["before"]["status"]=="OK" and p["after"]["status"]=="LIMIT" for p in pairs),
    )


def data():
    rows, notes = run.load(), reviews()
    if set(rows) != set(run.JOBS):
        raise SystemExit("Missing requests. Use --inspect for partial results.")
    baseline = previous.data()
    old = {a["label"]:a for a in baseline["answers"]}
    pairs = []
    for label, d in rows.items():
        marked = grade(d, notes)
        if not marked:
            raise SystemExit("Review " + label + " before publishing.")
        bits, note = marked
        c1, c2, fmt = map(int, bits)
        now = dict(d, answer=previous.display(d), c1=c1, c2=c2, fmt=fmt,
                   content=c1+c2, full=int(bits=="111"), note=note)
        before = old[d["baseline"]]
        if any(before[f] != d[f] for f in ("task","code","model")):
            raise ValueError("Unmatched question or model")
        pairs.append(dict(code=d["code"], task=d["task"], before=before, after=now))
    models = []
    for c, m in run.MODELS.items():
        selected = [p for p in pairs if p["code"]==c]
        if {p["task"] for p in selected} != set(run.BY_ID):
            raise ValueError("Question coverage mismatch")
        models.append(dict(code=c, name=m["name"], route=m["id"], price_source=m["price_source"],
                           input_rate=m["input_usd_m"], output_rate=m["output_usd_m"],
                           **compare(selected)))
    stamp = lambda x: datetime.fromisoformat(x["utc"]).astimezone(ZoneInfo("Europe/Zagreb")).date().isoformat()
    return dict(models=models, pairs=pairs, tasks=baseline["tasks"], areas=previous.AREAS,
                old_date=baseline["date"], date=max(map(stamp, rows.values())),
                old_limit=run.base.LIMIT, limit=run.LIMIT, cap=run.CAP,
                reference=[m for m in baseline["models"] if m["ref"]],
                total=sum(m["after"]["usd"] for m in models))


def build(path):
    if path.suffix.lower() != ".html":
        raise ValueError("Please use an HTML output path.")
    ds = data()
    template = (run.api.BASE/"round3_template.html").read_text(encoding="utf-8")
    raw = json.dumps(ds, ensure_ascii=False, separators=(",",":"), allow_nan=False)
    safe = raw.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    if template.count("PAIRED_DATA") != 1:
        raise ValueError("Unexpected template.")
    path.write_text(template.replace("PAIRED_DATA",safe),encoding="utf-8")
    with (run.OUT / "paired.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        cols = "label status c1 c2 content fmt full ms inp out usd answer note".split()
        writer.writerow(["model","task","content_delta"]+[r+"_"+k for r in ("r2","r3") for k in cols])
        for p in ds["pairs"]:
            values = [p[r][k] for r in ("before","after") for k in cols]
            writer.writerow([p["after"]["model"],p["task"],p["after"]["content"]-p["before"]["content"]]
                            + [run.api.clean(v) if isinstance(v,str) else v for v in values])
    print("Confirmed 60 matched pairs and wrote the offline comparison. USD",round(ds["total"],7))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inspect",action="store_true",help="List answers awaiting review without model IDs.")
    mode.add_argument("--html",type=Path,help="Write the offline comparison and paired TSV files.")
    args = parser.parse_args()
    if args.inspect:
        inspect()
    else:
        build(args.html)


if __name__ == "__main__":
    main()
