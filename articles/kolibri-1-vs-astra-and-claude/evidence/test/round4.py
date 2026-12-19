"""Complete the 8,192-token comparison with Astra and Claude. Offline without --send."""

import argparse
import json
import os
import time
from datetime import datetime, timezone
from urllib.error import HTTPError

if __package__:
    from . import round2 as base, round3 as european
else:
    import round2 as base
    import round3 as european

api = base.api
OUT = api.OUT / "round4"
LIMIT = european.LIMIT
CAP = 4.00
RESERVE = base.RESERVE
MODELS = {k: base.MODELS[k] for k in ("R01", "R02")}
TASKS, BY_ID, FINAL = base.TASKS, base.BY_ID, base.FINAL
PAIRS = [(key, code, tid) for key, (code, tid) in base.JOBS.items() if code in MODELS]
JOBS = {f"D{i:03d}": pair for i, pair in enumerate(PAIRS, 1)}
VERSION = base.digest(json.dumps([base.VERSION, PAIRS, LIMIT], sort_keys=True))
if (len(JOBS) != 60 or base.LIMIT != 1024 or LIMIT != 8192 or
        {m["id"] for m in MODELS.values()} != {"openai/gpt-6.3-astra", "anthropic/claude-fable-5-2"}):
    raise SystemExit("The baseline experiment has changed.")


def payload(code, tid):
    request = api.request_body(MODELS[code], BY_ID[tid])
    field = "max_completion_tokens" if code == "R01" else "max_tokens"
    if (request.get(field) != base.LIMIT or request.get("reasoning_effort") != "low" or
            len(request.keys() & {"max_tokens", "max_completion_tokens"}) != 1):
        raise SystemExit("Unexpected baseline settings.")
    request[field] = LIMIT
    return request


def verify_baseline():
    matched = european.load()
    if (set(matched) != set(european.JOBS) or
            any(x["status"] not in FINAL or x["limit"] != LIMIT for x in matched.values())):
        raise SystemExit("Check the saved European 8,192-token comparison first.")
    old = base.load()
    for prev, code, tid in PAIRS:
        if prev not in old or old[prev]["status"] not in FINAL:
            raise SystemExit("Missing or unresolved baseline " + prev)
        if old[prev]["version"] != base.VERSION or old[prev]["task"] != tid:
            raise SystemExit("Prompt or route mismatch at " + prev)
        payload(code, tid)


def load():
    rows = {}
    for path in sorted(OUT.glob("D???.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        label = path.stem
        prev, code, tid = JOBS[label]
        m = MODELS[code]
        if (d["label"], d["baseline"], d["code"], d["task"], d["model"], d["version"],
                d["limit"], d["request_hash"]) != (
                label, prev, code, tid, m["id"], VERSION, LIMIT,
                base.digest(json.dumps(payload(code, tid), sort_keys=True))):
            raise SystemExit("Saved request mismatch at " + label)
        if d["status"] in FINAL:
            if d["served"] not in (m["id"], m["engine"]) or d["usd"] != api.price(m, d["inp"], d["out"]):
                raise SystemExit("Check usage or route at " + label)
        rows[label] = d
    return rows


def reserve(label):
    return api.price(MODELS[JOBS[label][1]], RESERVE, LIMIT)


def status(rows):
    done = {k: v for k, v in rows.items() if v["status"] in FINAL}
    spent = sum(v["usd"] for v in done.values())
    missing = [k for k in JOBS if k not in done]
    print(f"Round 4: {len(done)}/60 attempts. USD {spent:.6f} of {CAP:.2f}. "
          f"Cutoffs: {sum(v['status']=='LIMIT' for v in done.values())}.")
    print(f"Maximum estimate if all {len(missing)} remaining calls use the full allowance: USD {sum(map(reserve, missing)):.6f}.")
    if missing:
        print(f"Maximum reserve per next call: USD {reserve(missing[0]):.6f}. "
              "Stop before the next request if that would exceed the cap.")
    for k, v in rows.items():
        if k not in done:
            print(k, v["status"])
    return spent


def send():
    rows = load()
    spent = status(rows)
    if any(d["status"] not in FINAL for d in rows.values()):
        raise SystemExit("Resolve the previous request before continuing. No automatic retries.")
    pending = [k for k in JOBS if k not in rows]
    if not pending:
        return
    verify_baseline()
    base.catalog(MODELS)
    key = os.getenv("OPPER_API_KEY", "").strip() or api.file_keys().get("OPPER_API_KEY", "")
    if not key or not key.isascii() or not key.isprintable() or " " in key or key.startswith("zpka_"):
        raise SystemExit("Check OPPER_API_KEY in the project .env.")
    for k in pending:
        if spent + reserve(k) > CAP:
            raise SystemExit("The next call could exceed the Round 4 spending limit.")
        prev, code, tid = JOBS[k]
        m = MODELS[code]
        q = payload(code, tid)
        path = OUT / (k + ".json")
        if path.exists():
            raise SystemExit("Existing record encountered. Stopping.")
        d = dict(label=k, code=code, task=tid, model=m["id"], baseline=prev, version=VERSION,
                 request_hash=base.digest(json.dumps(q, sort_keys=True)), limit=LIMIT,
                 utc=datetime.now(timezone.utc).isoformat(), status="PENDING")
        base.write_json(path, d)
        try:
            raw, served, elapsed = api.read_json(base.GATE, q, key, timeout=300)
            d.update(api.decode(m, raw, served, elapsed))
            if d.get("usd") is None:
                d["status"] = "MISSING USAGE"
        except HTTPError as exc:
            d["status"] = european.error_status(exc)
        except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError):
            d["status"] = "CHECK REQUEST"
        base.write_json(path, d)
        rows[k] = d
        if d["status"] not in FINAL:
            status(rows)
            raise SystemExit("Paused on " + d["status"] + ". No further requests sent.")
        spent += d["usd"]
        print(k, tid, d["status"], f"total USD {spent:.6f}", flush=True)
        if d["inp"] > RESERVE or d["out"] > LIMIT or spent >= CAP:
            raise SystemExit("Paused at the token or spending guard.")
        time.sleep(0.25)
    status(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--catalog", action="store_true", help="Check public route prices only.")
    mode.add_argument("--send", action="store_true", help="Send only outstanding Round 4 requests.")
    args = parser.parse_args()
    if args.catalog:
        base.catalog(MODELS)
    elif not args.send:
        status(load())
    else:
        os.umask(0o077)
        OUT.mkdir(parents=True, exist_ok=True)
        lock = OUT / ".active"
        try:
            lock.mkdir()
        except FileExistsError:
            raise SystemExit("Active or interrupted run. Inspect the saved records.")
        try:
            send()
        finally:
            lock.rmdir()


if __name__ == "__main__":
    main()
