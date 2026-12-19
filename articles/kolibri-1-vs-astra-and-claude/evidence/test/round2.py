"""Round 2. Offline by default. Only --send allows Opper inference."""

import argparse
import hashlib
import json
import math
import os
import time
from datetime import datetime, timezone
from urllib.error import HTTPError

if __package__:
    from . import api_test as api
else:
    import api_test as api

OUT = api.OUT / "round2"
TASKS = json.loads((api.BASE / "round2_tasks.json").read_text(encoding="utf-8"))
MODELS = {k: api.MODELBY[k] for k in ("M06", "M01", "R01", "R02")}
BY_ID = {t["id"]: t for t in TASKS}
CAP = 4.0
RESERVE = 2048
LIMIT = 1024
SEED = "round2-20261214"
GATE = "https://api.opper.ai/v3/compat/chat/completions"
assert api.GATES["Opper"][0] == GATE and api.LIMIT == LIMIT
assert len(BY_ID) == len(TASKS) == 30 and sum(t["lang"] == "HR" for t in TASKS) == 24
assert all(len(t["prompt"].encode()) + 512 <= RESERVE for t in TASKS)
assert all(m["gateway"] == "Opper" and m["effort"] == "low" for m in MODELS.values())


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


VERSION = digest(json.dumps([MODELS, TASKS, LIMIT, SEED], sort_keys=True))
JOBS = {}
for task in TASKS:
    order = sorted(MODELS, key=lambda c: digest(SEED + "/" + task["id"] + "/" + c))
    for code in order:
        JOBS[f"B{len(JOBS)+1:03d}"] = (code, task["id"])


def write_json(path, value):
    tmp = path.with_suffix(".new")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def catalog(models=None):
    """Validate the selected public catalog entries without sending a key."""
    selected = MODELS if models is None else models
    for m in selected.values():
        for attempt in range(2):
            data = api.read_json(m["price_source"])[0]
            records = [x for x in data.get("models", data.get("data", [])) if x["id"] == m["id"]]
            if len(records) != 1 or records[0]["model_id"] != m["engine"]:
                raise SystemExit("Model route or version has changed. Stopping.")
            rates = records[0].get("pricing") or {}
            if rates.get("billing_unit") != "per_mtok":
                raise SystemExit("Unverified billing unit. Stopping.")
            for side in ("input", "output"):
                v = rates.get(side)
                if isinstance(v, list) and v:
                    v = v[0]
                if type(v) not in (float, int) or not math.isfinite(v) or v < 0:
                    break
                if v > m[side + "_usd_m"] + 1e-10:
                    raise SystemExit("Price increase for " + m["id"] + ". Stopping.")
            else:
                break
            if attempt:
                raise SystemExit("Missing prices for " + m["id"] + ". Stopping.")
            time.sleep(1)
    print(f"Verified {len(selected)} Opper routes and prices.", flush=True)


FINAL = ("OK", "LIMIT", "NO RESPONSE")


def load():
    rows = {}
    for p in sorted(OUT.glob("B???.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        code, tid = JOBS[p.stem]
        m = MODELS[code]
        if (d.get("label"), d.get("version"), d.get("task"), d.get("code"), d.get("model")) != (
            p.stem, VERSION, tid, code, m["id"]
        ):
            raise SystemExit("Saved request mismatch at " + p.stem)
        if d["status"] in FINAL:
            if d.get("served") not in (m["id"], m["engine"]) or d.get("usd") != api.price(
                m, d["inp"], d["out"]
            ):
                raise SystemExit("Check model or usage at " + p.stem)
        rows[p.stem] = d
    return rows


def estimate(labels, inp, out):
    return sum(api.price(MODELS[JOBS[label][0]], inp, out) for label in labels)


def report(rows):
    done = {k: d for k, d in rows.items() if d["status"] in FINAL}
    spent = sum(d["usd"] for d in done.values())
    left = [label for label in JOBS if label not in done]
    print(f"Round 2 recorded {len(done)}/120, {len(left)} remaining. "
          f"Estimated spending USD {spent:.6f} of {CAP:.2f}. "
          f"Cut short {sum(d['status']=='LIMIT' for d in done.values())}.")
    print(f"Remaining estimate USD {estimate(left,500,400):.3f} at 500/400 tokens, "
          f"USD {estimate(left,800,LIMIT):.3f} at 800/{LIMIT}. "
          f"Conservative reserve USD {estimate(left,RESERVE,LIMIT):.3f}.")
    for k, d in rows.items():
        if k not in done:
            print(k, d["status"])
    return spent


def send(rows):
    spent = report(rows)
    if any(d["status"] not in FINAL for d in rows.values()):
        raise SystemExit("Unresolved request. No automatic retry.")
    pending = [label for label in JOBS if label not in rows]
    if not pending:
        return
    key = os.getenv("OPPER_API_KEY", "").strip() or api.file_keys().get("OPPER_API_KEY", "")
    if not key or not key.isascii() or not key.isprintable() or " " in key or key.startswith("zpka_"):
        raise SystemExit("Check OPPER_API_KEY in the project .env.")
    catalog()
    for label in pending:
        code, tid = JOBS[label]
        m = MODELS[code]
        if spent + api.price(m, RESERVE, LIMIT) > CAP:
            raise SystemExit("The next request could exceed the $4 Round 2 spending limit.")
        path = OUT / (label + ".json")
        if path.exists():
            raise SystemExit("Existing record detected. Stopping.")
        d = dict(version=VERSION, label=label, task=tid, code=code, model=m["id"],
                 utc=datetime.now(timezone.utc).isoformat(), status="PENDING")
        write_json(path, d)
        try:
            q = api.request_body(m, BY_ID[tid])
            d.update(api.decode(m, *api.read_json(GATE, q, key)))
            if d["usd"] is None:
                d["status"] = "MISSING USAGE"
        except HTTPError as exc:
            d["status"] = f"HTTP {exc.code}"
            try:
                body = exc.read(16384).decode("utf-8", "replace").lower()
                if exc.code == 402 or any(w in body for w in (
                    "insufficient credit", "insufficient balance", "insufficient_quota",
                    "payment required", "out of credits", "balance too low", "insufficient funds",
                    "not enough credits", "insufficient_credits", "budget exceeded"
                )):
                    d["status"] = "CREDIT STOP"
            except OSError:
                pass
        except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError):
            d["status"] = "CHECK REQUEST"
        rows[label] = d
        write_json(path, d)
        if d["status"] not in FINAL:
            report(rows)
            raise SystemExit("Stopped on " + d["status"] + ". Nothing else will be sent.")
        spent += d["usd"]
        print(label, tid, d["status"], f"total USD {spent:.6f}", flush=True)
        if d["inp"] > RESERVE or d["out"] > LIMIT or spent >= CAP:
            raise SystemExit("Paused on the token or spending guard.")
        time.sleep(0.25)
    report(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--catalog", action="store_true", help="Check public prices only.")
    mode.add_argument("--send", action="store_true", help="Use Opper credits for remaining tasks.")
    args = p.parse_args()
    if args.catalog:
        catalog()
    elif not args.send:
        report(load())
    else:
        os.umask(0o077)
        OUT.mkdir(parents=True, exist_ok=True)
        lock = OUT / ".active"
        try:
            lock.mkdir()
        except FileExistsError:
            raise SystemExit("A run is active or was interrupted. Review the saved requests.")
        try:
            send(load())
        finally:
            lock.rmdir()


if __name__ == "__main__":
    main()
