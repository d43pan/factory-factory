#!/usr/bin/env python3
"""Scaffold a runnable skeleton next to a factory design. Stdlib only; never overwrites a file.

    python3 scaffold.py factory/<slug>-factory.md

Reads the station table in part 05 and writes factory.json, foreman.py, one stub per station, gate.sh,
and the inbox / waiting / out / rejected / ledger folders. See references/scaffold.md.
"""
import json
import re
import shutil
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def stations_from(md: str) -> list[dict]:
    part = re.split(r"^## 05 · .*$", md, flags=re.M)
    if len(part) < 2:
        sys.exit("no `## 05 · Stations` section found")
    body = re.split(r"^## ", part[1], flags=re.M)[0]
    rows = [l for l in body.splitlines() if l.strip().startswith("|")]
    out = []
    for l in rows[2:]:  # skip header and divider
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) < 3 or not cells[1]:
            continue
        name = re.sub(r"\[([^\]]*)\]\([^)]*\)|[`*_]", r"\1", cells[1]).strip()
        worker = cells[2].lower()
        kind = "human" if "human" in worker and "agent" not in worker and "script" not in worker else \
               "agent" if "agent" in worker else "script"
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or f"station-{len(out) + 1}"
        out.append({"id": f"{len(out) + 1:02d}-{slug}", "name": name, "worker": kind,
                    "input": cells[3] if len(cells) > 3 else "", "output": cells[4] if len(cells) > 4 else ""})
    if not out:
        sys.exit("the station table in part 05 has no rows")
    return out


STUB = """#!/bin/sh
# Station {id}: {name}
# Worker: {worker}. Input: {input}. Output: {output}.
# Contract: read the unit as JSON on stdin, write it back (changed) as JSON on stdout, exit 0 when done.
# Add "cost_usd" to the unit if this station spends money (the foreman enforces the caps in factory.json).
# TODO: replace the line below with the real work.
cat
"""

GATE = """#!/bin/sh
# Quality gate (part 08). Exit 0 ships the unit; anything else rejects it, with stderr as the reason.
# Write one check per acceptance criterion in part 04. Until you do, the gate refuses everything.
cat >/dev/null
echo "gate has no checks yet: write them from part 04's acceptance criteria" >&2
exit 1
"""


def write(path: Path, text: str, mode_x: bool = False) -> None:
    if path.exists():
        print(f"kept      {path} (already exists)")
        return
    path.write_text(text)
    if mode_x:
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP)
    print(f"created   {path}")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    design = Path(sys.argv[1]).resolve()
    root = design.parent
    stations = stations_from(design.read_text())
    (root / "stations").mkdir(parents=True, exist_ok=True)
    for d in ("inbox", "waiting", "out", "rejected", "ledger"):
        (root / d).mkdir(exist_ok=True)
        keep = root / d / ".gitkeep"
        if not keep.exists():
            keep.write_text("")
    conf = {"name": design.stem, "design": design.name, "retries": 1, "max_units_per_run": 10,
            "budget": {"per_unit_usd": 0.50, "per_day_usd": 5.00, "_note": "set these from part 12"},
            "stations": [], "gate": {"id": "gate", "run": "stations/gate.sh", "worker": "script", "retries": 0}}
    for st in stations:
        entry = {"id": st["id"], "name": st["name"], "worker": st["worker"]}
        if st["worker"] != "human":
            entry["run"] = f"stations/{st['id']}.sh"
            write(root / entry["run"], STUB.format(**st), mode_x=True)
        conf["stations"].append(entry)
    write(root / "stations" / "gate.sh", GATE, mode_x=True)
    write(root / "factory.json", json.dumps(conf, indent=2) + "\n")
    if not (root / "foreman.py").exists():
        shutil.copy(HERE / "foreman.py", root / "foreman.py")
        print(f"created   {root / 'foreman.py'}")
    else:
        print(f"kept      {root / 'foreman.py'} (already exists)")
    print(f"\n{len(stations)} stations. Try: python3 {root.name}/foreman.py status")
    return 0


if __name__ == "__main__":
    sys.exit(main())
