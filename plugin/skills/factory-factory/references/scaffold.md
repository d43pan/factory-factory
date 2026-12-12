# The scaffold

`scripts/scaffold.py factory/<slug>-factory.md` reads the station table in part 05 and creates a runnable
skeleton next to the design. Stdlib Python only; nothing calls the network or a model until the user writes a
station that does.

```
factory/
  <slug>-factory.md     the design (13 parts)
  factory.json          stations, retries, budget caps, run limit   (parts 05, 07, 12)
  foreman.py            runs units through the stations             (part 07)
  stations/NN-name.sh   one stub per station, plus gate.sh          (parts 05, 08)
  inbox/                work orders waiting, one JSON file each     (part 03)
  waiting/              units parked at a human station             (parts 05, 12)
  out/                  shipped units                               (part 09)
  rejected/             units the gate or a station refused         (part 08)
  ledger/runs.jsonl     one line per station run: time, unit, ok, cost, seconds   (part 10)
  STOP                  create this file and nothing more runs      (part 12, kill switch)
```

## The station contract

A station is any command. It reads the unit as JSON on stdin and writes the unit (changed) as JSON on stdout.
Exit 0 means done; anything else means failed (the foreman retries, then rejects). A station may add
`"cost_usd": 0.02` to the unit it returns; the foreman adds it up and enforces the caps in `factory.json`.

A station with `"worker": "human"` doesn't run a command: the unit is parked in `waiting/` until someone runs
`python3 factory/foreman.py approve <unit-id>`, which sends it back to the line after that station.

`stations/gate.sh` is the quality gate: same contract, run after the last station; exit 0 ships the unit to
`out/`, anything else sends it to `rejected/` with the reason.

## Commands

```
python3 factory/foreman.py status            # counts per folder, spend today, STOP on/off
python3 factory/foreman.py run [--dry-run]   # process the inbox (up to max_units_per_run)
python3 factory/foreman.py approve <unit-id> # pass a unit through its human station
python3 factory/foreman.py add '<json>'      # drop a work order in the inbox
touch factory/STOP                           # kill switch; rm it to start again
```

## Filling it in

Replace each stub's body with the real work, one station at a time, and run the line with a single unit after
each change. Keep the gate strict from the start; loosen it with evidence from the ledger, not by feel.
