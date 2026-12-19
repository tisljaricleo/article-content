"""Challenge set for four models at 8,192 tokens. Offline without --send."""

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
OUT = api.OUT / "round5"
LIMIT = 8192
CAP = 4.00
RESERVE = 3072
MODELS = dict(base.MODELS)
TASKS = json.loads((api.BASE / "round5_tasks.json").read_text(encoding="utf-8"))
BY_ID = {t["id"]: t for t in TASKS}
FINAL = base.FINAL
SEED = "round5-20261214"
assert set(MODELS) == {"R01","R02","M01","M06"}
assert list(BY_ID) == [c + str(i) for c in "HDILPK" for i in range(1,6)]
assert len(TASKS) == 30 and sum(x["lang"] == "HR" for x in TASKS) == 24
assert sum("expected" in x for x in TASKS) == 16
assert all(len(x["prompt"].encode("utf-8")) + 512 <= RESERVE for x in TASKS)
assert all(x["gateway"] == "Opper" and x["effort"] == "low" for x in MODELS.values())

# Interleave subject areas. Each consecutive group of four covers one prompt.
JOBS = {}
for number in range(1,6):
    for area in "HDILPK":
        question = area + str(number)
        for model in sorted(MODELS, key=lambda code: base.digest(SEED+"/"+question+"/"+code)):
            JOBS[f"E{len(JOBS)+1:03d}"] = (model, question)
VERSION = base.digest(json.dumps([MODELS,TASKS,JOBS,LIMIT,SEED], sort_keys=True))


def payload(code, tid):
    request = api.request_body(MODELS[code], BY_ID[tid])
    field = "max_completion_tokens" if code == "R01" else "max_tokens"
    if (request.get(field) != base.LIMIT or request.get("reasoning_effort") != "low" or
            len(request.keys() & {"max_tokens", "max_completion_tokens"}) != 1):
        raise SystemExit("Unexpected baseline settings.")
    request[field] = LIMIT
    return request


def check_design():
    for code, tid in JOBS.values():
        body = payload(code, tid)
        if body["messages"] != [{"role":"user","content":BY_ID[tid]["prompt"]}]:
            raise ValueError("Unexpected prompt fields.")
    previous = {x["prompt"] for x in base.TASKS}
    if len({t["prompt"] for t in TASKS} - previous) != 30:
        raise ValueError("Questions must be new and distinct.")


def load():
    rows = {}
    for path in sorted(OUT.glob("E???.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        label = path.stem
        code, tid = JOBS[label]
        m = MODELS[code]
        if (d["label"], d["code"], d["task"], d["model"], d["version"],
                d["limit"], d["request_hash"]) != (
                label, code, tid, m["id"], VERSION, LIMIT,
                base.digest(json.dumps(payload(code, tid), sort_keys=True))):
            raise SystemExit("Saved request mismatch at " + label)
        if d["status"] in FINAL:
            if d.get("answer_sha256") != base.digest(d["answer"]):
                raise SystemExit("Answer digest mismatch at " + label)
            if d["served"] not in (m["id"], m["engine"]) or d["usd"] != api.price(m, d["inp"], d["out"]):
                raise SystemExit("Check usage or route at " + label)
        rows[label] = d
    return rows


def reserve(label):
    return api.price(MODELS[JOBS[label][0]], RESERVE, LIMIT)


def status(rows):
    done = {k: v for k, v in rows.items() if v["status"] in FINAL}
    spent = sum(v["usd"] for v in done.values())
    missing = [k for k in JOBS if k not in done]
    print(f"Round 5: {len(done)}/120 attempts. USD {spent:.6f} of {CAP:.2f}. "
          f"Cutoffs: {sum(v['status']=='LIMIT' for v in done.values())}.")
    if done:
        print(f"Extrapolated total at the observed mean: USD {120*spent/len(done):.6f}.")
    if missing:
        print(f"Reserve for the next call: USD {reserve(missing[0]):.6f}. "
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
    check_design()
    base.catalog(MODELS)
    key = os.getenv("OPPER_API_KEY", "").strip() or api.file_keys().get("OPPER_API_KEY", "")
    if not key or not key.isascii() or not key.isprintable() or " " in key or key.startswith("zpka_"):
        raise SystemExit("Check OPPER_API_KEY in the project .env.")
    for k in pending:
        if spent + reserve(k) > CAP:
            raise SystemExit("The next call could exceed the Round 5 spending limit.")
        code, tid = JOBS[k]
        m = MODELS[code]
        q = payload(code, tid)
        path = OUT / (k + ".json")
        if path.exists():
            raise SystemExit("Existing record encountered. Stopping.")
        d = dict(label=k, code=code, task=tid, model=m["id"], version=VERSION,
                 request_hash=base.digest(json.dumps(q, sort_keys=True)), limit=LIMIT,
                 utc=datetime.now(timezone.utc).isoformat(), status="PENDING")
        base.write_json(path, d)
        try:
            raw, served, elapsed = api.read_json(base.GATE, q, key, timeout=300)
            d.update(api.decode(m, raw, served, elapsed))
            d["completed_utc"] = datetime.now(timezone.utc).isoformat()
            d["response_sha256"] = base.digest(json.dumps(raw, sort_keys=True))
            if isinstance(raw.get("id"), str) and raw["id"]:
                d["response_id_sha256"] = base.digest(raw["id"])
            d["answer_sha256"] = base.digest(d["answer"])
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
    mode.add_argument("--send", action="store_true", help="Send only outstanding Round 5 requests.")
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
