#!/usr/bin/env python3
"""Foreman for a Factory Factory scaffold. Stdlib only.

    python3 factory/foreman.py status
    python3 factory/foreman.py run [--dry-run]
    python3 factory/foreman.py approve <unit-id>
    python3 factory/foreman.py add '{"title": "..."}'
    touch factory/STOP        # kill switch

Each station is a command that reads the unit as JSON on stdin and writes it back as JSON on stdout
(exit 0 = done). See factory.json for stations, retries and budget caps.
"""
import datetime as dt
import json
import subprocess
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONF = json.loads((HERE / "factory.json").read_text())
DIRS = {k: HERE / k for k in ("inbox", "waiting", "out", "rejected", "ledger")}
LEDGER = DIRS["ledger"] / "runs.jsonl"
STOP = HERE / "STOP"


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(rec: dict) -> None:
    DIRS["ledger"].mkdir(exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps({"at": now(), **rec}) + "\n")


def spent_today() -> float:
    if not LEDGER.exists():
        return 0.0
    today = now()[:10]
    total = 0.0
    for line in LEDGER.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("at", "").startswith(today):
            total += float(r.get("cost_usd") or 0)
    return total


def move(unit: dict, src: Path, folder: str) -> None:
    DIRS[folder].mkdir(exist_ok=True)
    (DIRS[folder] / src.name).write_text(json.dumps(unit, indent=2))
    if src.exists() and src.parent != DIRS[folder]:
        src.unlink()


def run_station(st: dict, unit: dict, dry: bool) -> tuple[bool, dict, str]:
    if dry:
        return True, unit, "dry run"
    cmd = st["run"]
    for attempt in range(int(st.get("retries", CONF.get("retries", 1))) + 1):
        t0 = time.time()
        try:
            p = subprocess.run(cmd, shell=True, cwd=HERE, input=json.dumps(unit), capture_output=True, text=True,
                               timeout=int(st.get("timeout_s", 600)))
            ok = p.returncode == 0
            out = json.loads(p.stdout) if ok and p.stdout.strip() else unit
            why = "" if ok else (p.stderr.strip() or f"exit {p.returncode}")[-500:]
        except (subprocess.TimeoutExpired, ValueError) as e:
            ok, out, why = False, unit, f"{type(e).__name__}: {e}"[:500]
        cost = float(out.get("cost_usd", 0) or 0) - float(unit.get("cost_usd", 0) or 0)
        log({"unit": unit["id"], "station": st["id"], "ok": ok, "attempt": attempt + 1,
             "cost_usd": round(max(cost, 0), 6), "secs": round(time.time() - t0, 2), "error": why or None})
        if ok:
            return True, out, ""
    return False, unit, why


def cmd_run(dry: bool) -> int:
    caps = CONF.get("budget", {})
    limit = int(CONF.get("max_units_per_run", 10))
    files = sorted(DIRS["inbox"].glob("*.json"))[:limit]
    if not files:
        print("inbox is empty")
    for f in files:
        if STOP.exists():
            print("STOP file present: the line is stopped")
            return 2
        if caps.get("per_day_usd") is not None and spent_today() >= float(caps["per_day_usd"]):
            print(f"daily budget of ${caps['per_day_usd']} reached; nothing more runs today")
            return 3
        unit = json.loads(f.read_text())
        unit.setdefault("id", f.stem)
        done = set(unit.get("done", []))
        print(f"unit {unit['id']}")
        for st in CONF["stations"] + [CONF["gate"]]:
            if st["id"] in done:
                continue
            if STOP.exists():
                print("  STOP file present: parked mid-line")
                return 2
            if st.get("worker") == "human" and st["id"] not in unit.get("approved", []):
                print(f"  {st['id']}: waiting for a human (foreman.py approve {unit['id']})")
                if not dry:
                    unit["waiting_at"] = st["id"]
                    move(unit, f, "waiting")
                break
            if st.get("worker") == "human":
                done.add(st["id"])
                continue
            ok, unit, why = run_station(st, unit, dry)
            if not ok:
                print(f"  {st['id']}: failed ({why[:120]})")
                unit["rejected_at"], unit["why"] = st["id"], why
                if not dry:
                    move(unit, f, "rejected")
                break
            done.add(st["id"])
            unit["done"] = sorted(done)
            per_unit = caps.get("per_unit_usd")
            if per_unit is not None and float(unit.get("cost_usd", 0) or 0) > float(per_unit):
                print(f"  over the per-unit cap of ${per_unit}: rejected")
                unit["rejected_at"], unit["why"] = st["id"], "per-unit budget cap"
                if not dry:
                    move(unit, f, "rejected")
                break
            print(f"  {st['id']}: ok")
        else:
            print("  shipped" if not dry else "  would ship")
            if not dry:
                unit["shipped"] = now()
                move(unit, f, "out")
    return 0


def cmd_status() -> int:
    for k in ("inbox", "waiting", "out", "rejected"):
        print(f"{k:9} {len(list(DIRS[k].glob('*.json'))) if DIRS[k].exists() else 0}")
    print(f"spent today ${spent_today():.4f} of ${CONF.get('budget', {}).get('per_day_usd', '∞')}")
    print("STOP is ON: nothing runs" if STOP.exists() else "STOP is off")
    return 0


def cmd_approve(uid: str) -> int:
    f = DIRS["waiting"] / f"{uid}.json"
    if not f.exists():
        print(f"no unit {uid} in waiting/")
        return 1
    unit = json.loads(f.read_text())
    unit.setdefault("approved", []).append(unit.pop("waiting_at", ""))
    log({"unit": uid, "station": unit["approved"][-1], "ok": True, "approved_by": "human"})
    move(unit, f, "inbox")
    print(f"approved {uid}; it continues on the next run")
    return 0


def cmd_add(raw: str) -> int:
    unit = json.loads(raw)
    unit.setdefault("id", dt.datetime.now().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4])
    DIRS["inbox"].mkdir(exist_ok=True)
    (DIRS["inbox"] / f"{unit['id']}.json").write_text(json.dumps(unit, indent=2))
    print(f"added {unit['id']}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    sys.exit({"status": lambda: cmd_status(), "run": lambda: cmd_run("--dry-run" in a),
              "approve": lambda: cmd_approve(a[1]), "add": lambda: cmd_add(a[1])}[a[0]]())
