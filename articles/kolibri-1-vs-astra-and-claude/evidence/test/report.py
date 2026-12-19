"""Build a private, offline comparison from saved requests and reviewed scores."""

import argparse
import hashlib
import json
import re
import statistics
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__:
    from . import api_test as run
else:
    import api_test as run

AREAS = ["Writing", "Documents", "Research", "Reasoning", "Data", "Code & SQL"]


def json_result(raw, target):
    """Audit one outer Markdown block separately, without changing the original grade."""
    gold = target.get("exact")
    if not isinstance(gold, (dict, list)):
        return None
    if raw["status"] != "OK":
        return "unfinished"
    answer = raw["answer"].strip()
    if run.exact_match(answer, gold):
        return "exact"
    fence = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", answer, re.IGNORECASE | re.DOTALL)
    if fence and run.exact_match(fence.group(1), gold):
        return "fenced"
    return "other"


def summarize(points):
    ok = [v for v in points if v["status"] == "OK"]
    scores = [v["score"] for v in points if v["score"] is not None]
    return {
        "n": len(points),
        "graded": len(scores),
        "ok": len(ok),
        "limit": sum(v["status"] == "LIMIT" for v in points),
        "cost": sum(v["usd"] or 0 for v in points),
        "median": statistics.median(v["ms"] for v in ok) if ok else None,
        "points": sum(scores),
        "full": scores.count(2),
        "partial": scores.count(1),
        "zero": scores.count(0),
        "score": 100 * sum(scores) / (2 * len(run.TASKS))
        if len(scores) == len(run.TASKS)
        else None,
    }


def data(rows, reviews):
    models = [
        dict(code=m["code"], name=m["name"], gateway=m["gateway"], ref=m["code"].startswith("R"))
        for m in run.MODELS
    ]
    tasks = [dict(t, group=AREAS[i // 5]) for i, t in enumerate(run.TASKS)]
    observations = []
    for label, code, task in run.JOBS:
        if label not in rows:
            continue
        raw = rows[label]
        if (raw["code"], raw["task"], raw["model"]) != (code, task, run.MODELBY[code]["id"]):
            raise ValueError(f"Mismatched request ID {label}")
        if raw["status"] not in ("OK", "LIMIT", "NO RESPONSE"):
            raise ValueError(f"Review {label} before finalizing.")
        answer = raw.get("answer", "")
        target = run.TASKBY[task]
        score = None
        note = "Awaiting review."
        if raw["status"] != "OK":
            score = 0
            note = "Output limit reached." if raw["status"] == "LIMIT" else "No usable answer."
        elif "exact" in target and run.exact_match(answer, target["exact"]):
            score = 2
            note = "Exact match, including the requested format."
        elif label in reviews:
            review = reviews[label]
            if (review["code"], review["task"], review["sha256"]) != (
                code,
                task,
                hashlib.sha256(answer.encode()).hexdigest(),
            ):
                raise ValueError(f"Stale review {label}")
            score = review["score"]
            if type(score) is not int or score not in (0, 1, 2):
                raise ValueError(f"Invalid score {label}")
            note = review["reason"]
        row = {
            key: raw.get(key)
            for key in ("code", "task", "utc", "ms", "status", "usd", "inp", "out")
        }
        # Abbreviate long preambles in the reader. The original response is kept separately.
        display = answer.strip()
        if raw["status"] != "OK":
            display = "No completed answer."
        elif "</think>" in display:
            display = "[Additional preamble omitted]\n" + display.rsplit("</think>", 1)[-1].lstrip()
        elif len(display) > 1400:
            display = "[Long opening omitted]\n" + display[-1050:]
        observations.append(
            dict(
                row,
                label=label,
                answer=display,
                score=score,
                note=note,
                json=json_result(raw, target),
            )
        )
    for m in models:
        vals = [x for x in observations if x["code"] == m["code"]]
        m.update(summarize(vals))
        m["areas"] = []
        for area in AREAS:
            ids = [t["task"] for t in tasks if t["group"] == area]
            selected = [x["score"] for x in vals if x["task"] in ids and x["score"] is not None]
            m["areas"].append(sum(selected) if len(selected) == len(ids) else None)
    dates = sorted(
        datetime.fromisoformat(d["utc"]).astimezone(ZoneInfo("Europe/Zagreb")).date().isoformat()
        for d in observations
    )
    return dict(
        models=models, tasks=tasks, answers=observations, areas=AREAS, dates=[dates[0], dates[-1]]
    )


def render(dataset, path):
    template = (run.BASE / "report_template.html").read_text(encoding="utf-8")
    text = json.dumps(dataset, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    text = text.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    assert template.count("CONTENT_GOES_HERE") == 1
    path.write_text(template.replace("CONTENT_GOES_HERE", text), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Output HTML file")
    options = parser.parse_args()
    if options.output.suffix.lower() != ".html":
        parser.error("Choose an .html output path.")
    reviews = json.loads((run.OUT / "reviewed.json").read_text(encoding="utf-8"))
    dataset = data(run.load_results(), reviews)
    if any(m["graded"] != len(run.TASKS) for m in dataset["models"] if m["gateway"] != "HF Space"):
        parser.error("Finish and review the metered requests before building the comparison.")
    if any(a["score"] is None for a in dataset["answers"]):
        parser.error("Review the remaining saved answers before rebuilding the comparison.")
    render(dataset, options.output)
    print("Wrote the offline comparison to", options.output)


if __name__ == "__main__":
    main()
