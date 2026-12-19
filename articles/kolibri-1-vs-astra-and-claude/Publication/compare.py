"""Reproduce the article's comparison, offline, with Python 3.9 or later.

Use python3 -B compare.py from the Publication folder. The default archive
is in the parent directory. An optional first argument can point to a copy.
For machine-readable output, pass --json. The archive is read without extraction.
"""

import argparse
import collections
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import statistics
from zipfile import ZipFile

ARCHIVE = "European-LLM-evidence-R1-R5.zip"
SHA256 = "c87434c5ca18ccb2eba506e4fde9c336637310d11acc0179da92341a3e4e7391"
NAMES = {"M06": "Kolibri-1", "R01": "GPT-6.3 Astra",
         "R02": "Claude Fable 5.2", "M01": "Mistral Large 4"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_source(path):
    check(hashlib.sha256(path.read_bytes()).hexdigest() == SHA256,
          "This file differs from the 14 December 2026 evidence release.")
    with ZipFile(path) as z:
        base = Path(ARCHIVE).stem + "/"
        rows = list(map(json.loads, z.read(base + "observations.jsonl").splitlines()))
        targets = {}
        for bank in ["round2_tasks", "round5_tasks"]:
            for task in json.loads(z.read(base + "test/" + bank + ".json")):
                if "expected" in task:
                    targets[task["prompt"]] = task["expected"]
    check(len(rows) == len({r["id"] for r in rows}) == 724, "Archive record count")
    return rows, targets


def cost(rows):
    return sum(Decimal(r["usd"]) for r in rows)


def points(rows):
    return sum(r["points"] for r in rows)


def passes(row):
    return row["checks"] == "111"


def usable_after_unwrapping(row, target):
    # Test exactly one outer Markdown fence. Never search prose for a JSON substring.
    if passes(row):
        return True
    if row["points"] != 2 or row["status"] != "OK":
        return False
    block = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", row["answer"].strip(), re.I | re.S)
    if not block:
        return False
    try:
        return json.loads(block[1]) == target
    except ValueError:
        return False


def calculate(rows, targets):
    paid = [r for r in rows if r["code"] != "M11"]
    check(len(paid) == 720, "Metered sample")
    result = {
        "metered": len(paid),
        "demos": len(rows) - len(paid),
        "questions": len({r["prompt"] for r in paid}),
        "estimated_usd": str(cost(paid)),
        "rounds": {},
        "models": {},
    }
    for n in range(1, 6):
        group = [r for r in paid if r["round"] == n]
        result["rounds"][n] = {"calls": len(group), "estimated_usd": str(cost(group))}

    # Count original observations once. Rounds 3 and 4 cover the same prompts
    # with different models. Round 5 has new prompts and recycles the task IDs.
    subset = [r for r in paid if r["round"] in (3, 4, 5)]
    check(len(subset) == 240 and all(r["cap"] == 8192 for r in subset), "Matched sample")
    by_model = {code: {r["prompt"]: r for r in subset if r["code"] == code} for code in NAMES}
    prompts = set(by_model["M06"])
    check(len(prompts) == 60 and all(set(m) == prompts for m in by_model.values()),
          "Prompt texts differ or repeat")
    check(len(prompts.intersection(targets)) == 32, "JSON sample")

    for code, by_prompt in by_model.items():
        group = list(by_prompt.values())
        finished = [r for r in group if r["status"] == "OK"]
        structured = [r for r in group if r["prompt"] in targets]
        hr = [r for r in group if r["language"] == "HR"]
        check(len(hr) == 48, "Croatian sample")
        areas = collections.defaultdict(list)
        for r in group:
            areas[r["area"]].append(r)
        check(len(areas) == 6 and all(len(g) == 10 for g in areas.values()), "Group sizes")
        result["models"][code] = {
            "name": NAMES[code], "calls": len(group), "finished": len(finished),
            "points": points(group), "full_passes": sum(map(passes, group)),
            "hr_points": points(hr), "en_points": points(group) - points(hr),
            "median_seconds": statistics.median(r["ms"] for r in finished) / 1000,
            "estimated_usd": str(cost(group)),
            "output_tokens": sum(r["output_tokens"] for r in group),
            "area_points": {name: points(g) for name, g in areas.items()},
            "json_correct": sum(r["points"] == 2 for r in structured),
            "json_ready": sum(map(passes, structured)),
            "json_after_fence_removal": sum(usable_after_unwrapping(r, targets[r["prompt"]])
                                             for r in structured),
        }

    result["all_three_full_content"] = sum(
        all(by_model[c][p]["points"] == 2 for c in ("M06", "R01", "R02")) for p in prompts
    )
    result["kolibri_vs"] = {}
    k = by_model["M06"]
    for code in ("R01", "R02", "M01"):
        other = by_model[code]
        savings = cost(other.values()) - cost(k.values())
        result["kolibri_vs"][code] = {
            "saved_usd": str(savings),
            "saved_percent": float(100 * savings / cost(other.values())),
            "kolibri_only_full_pass": sum(passes(k[p]) and not passes(other[p]) for p in prompts),
            "other_only_full_pass": sum(passes(other[p]) and not passes(k[p]) for p in prompts),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?",
                        default=Path(__file__).resolve().parent.parent / ARCHIVE)
    parser.add_argument("--json", action="store_true", help="Print all calculated fields as JSON.")
    args = parser.parse_args()
    result = calculate(*read_source(args.archive))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"Five rounds, {result['metered']} metered calls, {result['demos']} separate demos, "
          f"{result['questions']} questions. Estimated USD {result['estimated_usd']}.")
    print("\n60 prompts per model, 48 in Croatian, 8,192 output tokens allowed per call.")
    print("Model                Points    Full    HR    JSON correct/ready    Median s    USD total")
    for m in result["models"].values():
        print(f"{m['name']:<22}{m['points']:>4} {m['full_passes']:>7} {m['hr_points']:>5} "
              f"{m['json_correct']:>11}/{m['json_ready']:<10}{m['median_seconds']:>8.4f} "
              f"{m['estimated_usd']:>12}")
    print("\nFull content points for Kolibri, Astra and Claude on the same prompt:",
          result["all_three_full_content"])
    for code, values in result["kolibri_vs"].items():
        print(f"Kolibri-1 vs {NAMES[code]} saved USD {values['saved_usd']} "
              f"({values['saved_percent']:.1f}%).")
    print("Use --json for task groups, token counts and additional comparisons.")


if __name__ == "__main__":
    main()
