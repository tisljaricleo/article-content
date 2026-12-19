"""Compare models using Opper, Public AI and the free FLUNG demo. The default plan runs offline."""

import argparse
import getpass
import hashlib
import json
import math
import os
import re
import sys
import time
import warnings
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

if __package__:
    from . import flung
else:
    import flung

BASE = Path(__file__).resolve().parent
OUT = BASE / "results"
ENV_FILE = BASE.parent / ".env"
MODELS = json.loads((BASE / "models.json").read_text(encoding="utf-8"))["models"]
TASKS = json.loads((BASE / "tasks.json").read_text(encoding="utf-8"))
GATES = {
    "Opper": ("https://api.opper.ai/v3/compat/chat/completions", "OPPER_API_KEY"),
    "Public AI": ("https://api.publicai.co/v1/chat/completions", "PUBLICAI_API_KEY"),
}
LIMIT = 1024
MAX_INPUT = 500  # Reserve for estimates. Check actual usage after each call.
PILOT_INPUT = {"M10": 1156}  # Bielik reported 1,156 input tokens on the short P1 prompt.
STOP_USD = 4.00  # Estimated token spend before fees and taxes.
SEED = "20261213"
VERSION = hashlib.sha256(
    json.dumps([MODELS, TASKS, LIMIT, SEED], sort_keys=True).encode()
).hexdigest()
MODELBY = {m["code"]: m for m in MODELS}
TASKBY = {t["task"]: t for t in TASKS}
METERED = [m for m in MODELS if m["gateway"] in GATES]
FLUNG = MODELBY["M11"]


def jobs():
    # Group scores by task and shuffle the model order separately for each task.
    rows = []
    for t in TASKS:
        ordered = sorted(
            MODELS,
            key=lambda m: hashlib.sha256(
                (SEED + "/" + t["task"] + "/" + m["code"]).encode()
            ).hexdigest(),
        )
        for m in ordered:
            rows.append(("A%03d" % (len(rows) + 1), m["code"], t["task"]))
    return rows


JOBS = jobs()
IDS = {(m, t): label for label, m, t in JOBS}


def price(m, inp, out):
    if m.get("billing") == "anonymous_quota_only":
        return 0
    return (inp * m["input_usd_m"] + out * m["output_usd_m"]) / 1e6


def input_reserve(code):
    """Keep the original allowance for prompt variation above verified pilot usage."""
    return MAX_INPUT + PILOT_INPUT.get(code, 0)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kw):
        return None


def read_json(url, payload=None, key=None, *, timeout=90):
    if not url.startswith(("https://api.opper.ai/", "https://api.publicai.co/")):
        raise ValueError("Unknown API endpoint.")
    headers = {"User-Agent": "EU-LLM-pilot/1.0", "Accept": "application/json"}
    data = None
    if key:
        if url not in [g[0] for g in GATES.values()]:
            raise ValueError("Unexpected endpoint for an authenticated request.")
        headers.update({"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        data = json.dumps(payload, ensure_ascii=False).encode()
    request = Request(url, headers=headers, data=data)
    start = time.perf_counter()
    with build_opener(NoRedirect).open(request, timeout=timeout) as response:
        raw = response.read()
        elapsed = round(1000 * (time.perf_counter() - start))
        return json.loads(raw), response.headers.get("X-Opper-Served-Model"), elapsed


def catalog():
    """Check model availability and prices anonymously without changing the model list."""
    cache = {}
    for m in METERED:
        url = m["price_source"]
        for attempt in range(2):
            if url not in cache:
                cache[url] = read_json(url)[0]
            data = cache[url]
            matches = [z for z in data.get("models", data.get("data", [])) if z["id"] == m["id"]]
            if len(matches) != 1 or matches[0].get("model_id", m["id"]) != m["engine"]:
                raise SystemExit("Check the model ID or revision for " + m["id"])
            rates = matches[0].get("pricing") or {}
            if rates.get("billing_unit", "per_mtok") != "per_mtok":
                raise SystemExit("Check the billing unit for " + m["id"])
            for k in ("input", "output"):
                rate = rates.get(k)
                if isinstance(rate, list) and rate:
                    rate = rate[0]
                if type(rate) not in (int, float) or not math.isfinite(rate) or rate < 0:
                    break
                if rate > m[k + "_usd_m"] + 1e-8:
                    raise SystemExit("Update the price before sending requests to " + m["id"])
            else:
                break
            # Retry only the public catalog lookup. Never retry a model request automatically.
            if attempt:
                raise SystemExit(
                    "Could not verify the price for "
                    + m["id"]
                    + ". No requests sent in this phase."
                )
            del cache[url]
            time.sleep(0.5)
    print(
        f"Verified {len(METERED)} models on Opper and Public AI. Prices are within the estimates."
    )


def request_body(m, t):
    # Send only the prompt. Keep scoring criteria and other models’ responses private.
    q = {"model": m["id"], "messages": [{"role": "user", "content": t["prompt"]}], "stream": False}
    q["max_completion_tokens" if m["code"] == "R01" else "max_tokens"] = LIMIT
    if m["effort"]:
        q["reasoning_effort"] = m["effort"]
    return q


def unique_object(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def exact_match(answer, gold):
    if isinstance(gold, str):
        return answer.strip() == gold
    try:
        x = json.loads(answer, object_pairs_hook=unique_object)
    except (ValueError, RecursionError):
        return False

    def equal(a, b):
        if isinstance(b, dict):
            return isinstance(a, dict) and set(a) == set(b) and all(equal(a[k], b[k]) for k in a)
        if isinstance(b, list):
            return (
                isinstance(a, list) and len(a) == len(b) and all(equal(i, j) for i, j in zip(a, b))
            )
        return (
            type(a) is type(b) or (type(a) in (float, int) and type(b) in (float, int))
        ) and a == b

    return equal(x, gold)


def decode(m, data, served, elapsed):
    choice = data["choices"][0]
    answer = choice["message"].get("content") or ""
    if not isinstance(answer, str):
        raise ValueError("Expected a text response.")
    u = data.get("usage") or {}
    n, o = u.get("prompt_tokens"), u.get("completion_tokens")
    ok = all(type(x) is int and x >= 0 for x in (n, o))
    actual = (
        served or ((data.get("meta") or {}).get("routing") or {}).get("served") or data.get("model")
    )
    stop = choice.get("finish_reason")
    status = (
        "OK"
        if answer.strip() and stop == "stop"
        else ("LIMIT" if stop == "length" else "NO RESPONSE")
    )
    if actual not in (m["id"], m["engine"]):
        status = "CHECK MODEL"
    return dict(
        status=status,
        served=actual,
        ms=elapsed,
        answer=answer,
        finish=stop,
        inp=n,
        out=o,
        usd=price(m, n, o) if ok else None,
    )


def clean(s):
    # Escape formulas in spreadsheet cells. Preserve the original response in JSON.
    text = str(s).replace("\r", "").replace("\n", " ↵ ").replace("\t", "    ").replace("\x00", "")
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


def exports(rows):
    # Keep the existing workbook's status codes separate from internal English logs.
    labels = json.loads((BASE / "workbook_statuses.json").read_text(encoding="utf-8"))
    review_path = OUT / "reviewed.json"
    reviews = json.loads(review_path.read_text(encoding="utf-8")) if review_path.exists() else {}
    results = []
    for label, code, task in JOBS:
        d = rows.get(label, {})
        a, t = d.get("answer", ""), TASKBY[task]
        points = ""
        if d.get("status") == "OK" and "exact" in t and exact_match(a, t["exact"]):
            points = 2
        elif d.get("status") in ("LIMIT", "NO RESPONSE"):
            points = 0
        elif d.get("status") == "OK" and label in reviews:
            # Retain human-reviewed scores only for the exact response that was reviewed.
            review = reviews[label]
            if (
                review["task"] == task
                and review["code"] == code
                and review["sha256"] == hashlib.sha256(a.encode("utf-8")).hexdigest()
                and type(review["score"]) is int
                and review["score"] in (0, 1, 2)
            ):
                points = review["score"]
        results.append(
            [label, task, points, clean(a) if d.get("status") == "OK" else d.get("status", "")]
        )
    logs = []
    for m in MODELS:
        for t in TASKS:
            label = IDS[(m["code"], t["task"])]
            d = rows.get(label, {})
            status = d.get("status")
            logs.append(
                [
                    label,
                    m["code"],
                    t["task"],
                    labels.get(status, status),
                    d.get("ms"),
                    d.get("inp"),
                    d.get("out"),
                ]
            )
    for name, table in [("scores.tsv", results), ("measurements.tsv", logs)]:
        path = OUT / name
        path.write_text(
            "".join("\t".join("" if x is None else str(x) for x in row) + "\n" for row in table),
            encoding="utf-8",
        )


def save(row):
    filename = OUT / (row["label"] + ".json")
    tmp = filename.with_suffix(".tmp")
    tmp.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(filename)


def run_flung(rows):
    """Keep the free demo quota independent of metered requests."""
    queue = [(label, task) for label, code, task in JOBS if code == "M11" and label not in rows]
    if not queue:
        exports(rows)
        print("No FLUNG requests remain.")
        return
    flung.check(FLUNG)
    try:
        for label, task in queue:
            stamp = datetime.now(timezone.utc).isoformat()
            try:
                reply = flung.generate(FLUNG, TASKBY[task]["prompt"])
            except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
                raise SystemExit(
                    f"FLUNG stopped on {task} ({exc}). Check the quota and availability before resuming manually."
                )
            row = dict(
                label=label,
                code="M11",
                task=task,
                version=VERSION,
                model=FLUNG["id"],
                utc=stamp,
                **reply,
            )
            save(row)
            rows[label] = row
            print(label, "M11", task, row["status"], row["ms"], "ms", flush=True)
            time.sleep(1)
    finally:
        exports(rows)


def file_keys():
    """Read only the two supported variables. Never execute the file as a shell script."""
    try:
        lines = ENV_FILE.read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError):
        raise SystemExit(
            "Cannot read the project .env file. Check its permissions and UTF-8 encoding."
        )

    allowed = {name for _, name in GATES.values()}
    values = {}
    for number, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        name, separator, raw = line.partition("=")
        name = name.strip()
        if not separator:
            raise SystemExit(f"Expected NAME=value in .env on line {number}.")
        if name not in allowed:
            continue
        if name in values:
            raise SystemExit(f"Duplicate {name} in .env on line {number}.")
        raw = raw.strip()
        if raw.startswith("#"):
            raw = ""
        match = re.fullmatch(r"""(?:"([^"]*)"|'([^']*)'|([^\s'"]*))(?:\s+#.*)?""", raw)
        if not match:
            raise SystemExit(f"Check the value for {name} in .env on line {number}.")
        values[name] = next(value for value in match.groups() if value is not None).strip()
    return values


def read_keys(*, check_only=False):
    """Prefer exported values, then the project .env, then a hidden prompt."""
    configured = file_keys()
    keys = {}
    for service, (_, env) in GATES.items():
        key = os.getenv(env, "").strip()
        source = "environment" if key else ".env"
        key = key or configured.get(env, "")
        if check_only:
            print(f"{env} is configured via {source}." if key else f"{env} is missing.")
            if not key:
                continue
        if not key and sys.stdin.isatty():
            # Refuse the getpass fallback if the terminal cannot hide input.
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                try:
                    key = getpass.getpass(f"Enter your {service} API key (hidden) ").strip()
                except getpass.GetPassWarning:
                    raise SystemExit("Cannot hide input. Set the key in .env or run in Terminal.")
        if not key:
            raise SystemExit(f"Set {env} in the project .env file or your environment.")
        if not key.isascii() or not key.isprintable() or " " in key:
            raise SystemExit(f"Check {env}. Enter only the API key without spaces.")
        if (service == "Opper" and key.startswith("zpka_")) or (
            service == "Public AI" and key.startswith("op-")
        ):
            raise SystemExit(
                f"{env} looks like a key for the other provider. Check the two values."
            )
        if key in keys.values():
            raise SystemExit("Opper and Public AI require different keys.")
        keys[service] = key
    if check_only and len(keys) != len(GATES):
        raise SystemExit("Add the missing keys to the project .env file and run check-keys again.")
    return keys


def load_results():
    rows = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in OUT.glob("A???.json")}
    if any(d.get("version") != VERSION for d in rows.values()):
        raise SystemExit(
            "Tasks or models have changed. Move the previous results to a separate folder before proceeding."
        )
    sample = json.loads((BASE / "flung_p1.json").read_text(encoding="utf-8"))
    if (
        sample["prompt"] != TASKBY["P1"]["prompt"]
        or sample["model"] != FLUNG["id"]
        or sample["space_revision"] != FLUNG["space_revision"]
        or sample["settings"] != flung.SETTINGS
    ):
        raise SystemExit("The saved FLUNG P1 response does not match the test settings.")
    label = IDS[("M11", "P1")]
    rows.setdefault(label, dict(sample, label=label, version=VERSION))
    return rows


def show_status(rows):
    pilot = [IDS[(m["code"], "P1")] for m in METERED]
    complete = sum(rows.get(label, {}).get("status") == "OK" for label in pilot)
    remaining = sum(
        code != "M11" and task != "P1" and label not in rows for label, code, task in JOBS
    )
    demo = sum(row["code"] == "M11" for row in rows.values())
    cost = sum(row.get("usd") or 0 for row in rows.values())
    print(f"Pilot requests completed successfully: {complete}/{len(pilot)}.")
    print(f"Unsent follow-up requests: {remaining} metered, {len(TASKS) - demo} free FLUNG.")
    print(f"Recorded token cost at list prices: ${cost:.6f} before fees and taxes.")
    for label, row in rows.items():
        if row.get("status") != "OK" or row.get("usd") is None:
            print(f"Review {label} ({row['code']}, {row['task']}). Status {row.get('status')}.")


def measured(mode, session=None):
    rows = load_results()
    if mode == "flung":
        run_flung(rows)
        return
    if mode == "export":
        exports(rows)
        return
    if mode == "resume" and not all(
        rows.get(IDS[(m["code"], "P1")], {}).get("status") == "OK" for m in METERED
    ):
        raise SystemExit("Complete the P1 pilot for all 12 metered models before resuming.")
    queue = [
        r
        for r in JOBS
        if r[1] != "M11" and r[0] not in rows and (r[2] == "P1") == (mode == "pilot")
    ]
    if not queue:
        exports(rows)
        print("No requests remain in this phase.")
        return
    if any(d.get("usd") is None or d["status"] == "CHECK MODEL" for d in rows.values()):
        raise SystemExit("Check incomplete requests, model IDs and usage before resuming.")
    catalog()
    if session is None:
        keys = read_keys()
    else:
        base = sum(
            price(MODELBY[code], max(300, PILOT_INPUT.get(code, 0)), 400) for _, code, _ in queue
        )
        high = sum(price(MODELBY[code], input_reserve(code), LIMIT) for _, code, _ in queue)
        print(f"\nThis phase will send {len(queue)} requests.")
        print(
            f"Estimated cost is ${base:.2f} or ${high:.2f} with higher usage, before fees and taxes."
        )
        if not session:
            session.update(read_keys())
        word = "YES" if mode == "pilot" else "CONTINUE"
        if (
            input(f"Type {word} to send the requests or press Enter to exit. ").strip().upper()
            != word
        ):
            print("No requests were sent in this phase.")
            raise SystemExit(0)
        keys = session
    spent = sum(d["usd"] for d in rows.values())
    try:
        for label, code, task in queue:
            m, t = MODELBY[code], TASKBY[task]
            reserve = input_reserve(code)
            if spent + price(m, reserve, LIMIT) > STOP_USD:
                raise SystemExit(
                    "The next request could exceed the spending limit. Check both balances."
                )
            record = dict(
                label=label,
                code=code,
                task=task,
                version=VERSION,
                model=m["id"],
                utc=datetime.now(timezone.utc).isoformat(),
                status="INTERRUPTED",
            )
            save(record)  # Do not retry a request if its outcome is unknown.
            rows[label] = record
            try:
                record.update(
                    decode(
                        m,
                        *read_json(GATES[m["gateway"]][0], request_body(m, t), keys[m["gateway"]]),
                    )
                )
            except HTTPError as exc:
                record["status"] = "HTTP " + str(exc.code)
            except (OSError, ValueError, TypeError, KeyError, IndexError):
                record["status"] = "ERROR"
            save(record)
            print(label, code, task, record["status"], record.get("ms", "—"), "ms", flush=True)
            if record.get("usd") is None or record["status"] == "CHECK MODEL":
                raise SystemExit(
                    "Paused. Check the response, billing and model ID. No automatic retries."
                )
            spent += record["usd"]
            if record["out"] > LIMIT or record["inp"] > reserve or spent >= STOP_USD:
                raise SystemExit(
                    f"Paused after saving {code} {task}. Input tokens {record['inp']} "
                    f"(reserve {reserve}), output tokens {record['out']} (limit {LIMIT}), "
                    f"estimated spend ${spent:.6f} (limit ${STOP_USD:.2f}). Review before resuming."
                )
            time.sleep(0.35)
    finally:
        exports(rows)
        show_status(rows)


def guided_run():
    if not sys.stdin.isatty():
        raise SystemExit("Open the launcher in Terminal for interactive confirmation.")
    print("European LLM benchmark | Opper and Public AI")
    print("The pilot sends only task P1. The remaining requests require a separate confirmation.")
    session = {}
    try:
        measured("pilot", session)
        for model in METERED:
            label = IDS[(model["code"], "P1")]
            if (
                json.loads((OUT / (label + ".json")).read_text(encoding="utf-8")).get("status")
                != "OK"
            ):
                raise SystemExit("Review the pilot results before continuing.")
        print("\nPilot complete. Check both balances before continuing.")
        print("Results saved in " + str(OUT))
        measured("resume", session)
    finally:
        session.clear()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "phase",
        nargs="?",
        default="plan",
        choices=(
            "plan",
            "status",
            "check-keys",
            "catalog",
            "guided",
            "pilot",
            "resume",
            "flung",
            "export",
        ),
        help="Use check-keys for an offline configuration check or guided for the interactive benchmark.",
    )
    parser.add_argument(
        "--send",
        action="store_true",
        help="Send prompts for the selected phase. The pilot and remaining metered requests use credit.",
    )
    args = parser.parse_args()
    if args.phase == "status":
        show_status(load_results())
        return
    if args.phase == "check-keys":
        read_keys(check_only=True)
        print("Offline check complete. The providers have not authenticated these keys.")
        return
    if args.phase == "catalog":
        catalog()
        flung.check(FLUNG)
        print("Verified the official FLUNG 8B demo API schema.")
        return
    if args.phase == "plan" or (args.phase != "export" and not args.send):
        print(
            f"{len(MODELS)} models × {len(TASKS)} tasks = {len(JOBS)} requests. No requests sent."
        )
        print(
            "Opper and Public AI cover 360 requests. FLUNG uses a free quota for 30, including the saved P1 response."
        )
        for n, o in ((300, 400), (MAX_INPUT, LIMIT)):
            amount = sum(price(m, n, o) for m in MODELS) * len(TASKS)
            print(
                f"{n} input and {o} output tokens per request. Estimated total ${amount:.4f} before fees and taxes."
            )
        return
    OUT.mkdir(exist_ok=True, mode=0o700)
    lock = OUT / ".running.lock"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError:
        raise SystemExit(
            "Another run is active or a previous run was interrupted. Check the results folder."
        )
    try:
        if args.phase == "guided":
            guided_run()
        else:
            measured(args.phase)
    finally:
        lock.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nInterrupted.")
    except (HTTPError, URLError, OSError, ValueError, KeyError) as exc:
        sys.exit("Could not verify or save data (" + type(exc).__name__ + "). " + str(exc))
