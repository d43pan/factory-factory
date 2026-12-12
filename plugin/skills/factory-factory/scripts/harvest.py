#!/usr/bin/env python3
"""Find the work you keep repeating: across git repos and agent session histories. Stdlib only.

Read-only and local: nothing is sent anywhere. Writes one markdown report (default factory/harvest.md) with
clusters of repeated work and a few redacted examples, small enough for an agent to read.

    python3 harvest.py --repos .                         # this project
    python3 harvest.py --repos ~/code/a ~/code/b         # several projects
    python3 harvest.py --all-repos                       # every git repo under the usual folders
    python3 harvest.py --all-repos --sessions all        # ... plus every agent history it can find
    python3 harvest.py --sessions claude,codex --since 90
    python3 harvest.py --list                            # what it can see, without reading anything

Session sources: claude (Claude Code), codex (Codex CLI), opencode (OpenCode), gemini (Gemini CLI),
aider (Aider, per repo), shell (bash/zsh/fish history). Use --sessions none to skip them.
"""
import argparse
import collections
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
REPO_ROOTS = ["development", "dev", "code", "src", "projects", "repos", "work", "git", "github", "Documents/GitHub", "ai"]
SOURCES = ["claude", "codex", "opencode", "gemini", "aider", "shell"]
STOP = set("""a an the and or but if then else of to in on at for from by with about into onto over under up down
out off is are was were be been being am do does did done have has had having i me my we our you your it its this
that these those there here what which who whom whose when where why how can could should would will shall may
might must please just also not no yes ok okay so very really let lets let's like want need make get got go going
some any all each every more most other such than too again now new use using via etc im i'm it's dont don't can't
one two three thing things stuff way bit lot see look give tell show help try sure same""".split())
SECRET = [re.compile(p) for p in (r"sk-[A-Za-z0-9_-]{16,}", r"gh[pousr]_[A-Za-z0-9]{20,}", r"xox[abpr]-[A-Za-z0-9-]{10,}",
                                   r"AKIA[0-9A-Z]{16}", r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}", r"\b[A-Za-z0-9+/=_-]{40,}\b",
                                   r"(?i)(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S+")]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def redact(t: str) -> str:
    for rx in SECRET:
        t = rx.sub("[redacted]", t)
    return EMAIL.sub("[email]", t)


def short(t: str, n: int = 150) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    return redact(t[:n] + ("…" if len(t) > n else ""))


def tokens(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-z][a-z0-9+#.-]{2,}", t.lower()) if w not in STOP and not w.isdigit()]


# ---------- repos ----------
def find_repos(max_depth: int = 3) -> list[Path]:
    found = []
    for r in REPO_ROOTS:
        base = HOME / r
        if not base.is_dir():
            continue
        for dirpath, dirnames, _ in os.walk(base):
            depth = len(Path(dirpath).relative_to(base).parts)
            if ".git" in dirnames or (Path(dirpath) / ".git").is_file():
                found.append(Path(dirpath))
                dirnames[:] = []
                continue
            dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("node_modules", "vendor", "venv")]
            if depth >= max_depth:
                dirnames[:] = []
    return sorted(set(found))


def shape(subject: str) -> str:
    """Commit subject -> its repeatable shape: 'weekly report: client-a 2026-09-14' -> 'weekly report client'."""
    s = re.sub(r"\b[0-9a-f]{7,40}\b|\d[\d.:/-]*|v\d\S*", " ", subject.lower())
    s = re.sub(r"[^a-z: ]+", " ", s)
    head = s.split(":")[0] if ":" in s and len(s.split(":")[0].split()) <= 3 else ""
    words = [w for w in s.replace(":", " ").split() if w not in STOP][:3]
    return (head.strip() + ": " if head and head.strip() not in words[:1] else "") + " ".join(words)


def harvest_repo(path: Path, since_days: int) -> dict:
    since = f"--since={since_days} days ago"
    def git(*a):
        r = subprocess.run(["git", "-C", str(path), *a], capture_output=True, text=True, timeout=120)
        return r.stdout if r.returncode == 0 else ""
    log = git("log", since, "--no-merges", "--pretty=%ad\t%s", "--date=short")
    rows = [l.split("\t", 1) for l in log.splitlines() if "\t" in l]
    shapes = collections.defaultdict(list)
    for d, s in rows:
        shapes[shape(s)].append((d, s))
    files = git("log", since, "--no-merges", "--name-only", "--pretty=format:")
    dirs = collections.Counter(str(Path(f).parent) for f in files.splitlines() if f.strip())
    added = git("log", since, "--no-merges", "--diff-filter=A", "--name-only", "--pretty=format:")
    fam = collections.Counter(str(Path(f).parent) + "/*" + Path(f).suffix for f in added.splitlines() if f.strip())
    return {"repo": str(path), "commits": len(rows),
            "shapes": sorted(((k, v) for k, v in shapes.items() if len(v) >= 3 and k.strip()), key=lambda kv: -len(kv[1]))[:12],
            "dirs": dirs.most_common(8), "families": [(k, n) for k, n in fam.most_common(8) if n >= 4]}


# ---------- agent sessions ----------
def _ts(x) -> str:
    try:
        if isinstance(x, (int, float)):
            return dt.datetime.fromtimestamp(x / 1000 if x > 1e11 else x, dt.timezone.utc).strftime("%Y-%m-%d")
        return str(x)[:10]
    except (ValueError, OverflowError, OSError):
        return ""


NOISE = re.compile(r"^\s*(<|#\s*AGENTS\.md|Caveat:|\[Request interrupted|This session is being continued)", re.I)


def from_claude():
    for f in (HOME / ".claude" / "projects").glob("*/*.jsonl"):
        try:
            for line in f.open(errors="replace"):
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
                    continue
                c = (d.get("message") or {}).get("content")
                text = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
                if text and not NOISE.match(text):
                    yield "claude", d.get("cwd", ""), _ts(d.get("timestamp")), text, d.get("sessionId") or f.stem
        except OSError:
            continue


def from_codex():
    cwd = {}
    for f in (HOME / ".codex" / "sessions").rglob("*.jsonl"):
        try:
            with f.open(errors="replace") as fh:
                d = json.loads(fh.readline() or "{}")
            p = d.get("payload") or {}
            if d.get("type") == "session_meta":
                cwd[p.get("id") or p.get("session_id")] = p.get("cwd", "")
        except (OSError, ValueError):
            continue
    h = HOME / ".codex" / "history.jsonl"
    if h.exists():
        for line in h.open(errors="replace"):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("text") and not NOISE.match(d["text"]):
                yield "codex", cwd.get(d.get("session_id"), ""), _ts(d.get("ts")), d["text"], d.get("session_id")


def from_opencode():
    base = HOME / ".local" / "share" / "opencode"
    db = base / "opencode.db"
    seen = set()
    if db.exists():
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            dirs = dict(con.execute("select id, directory from session"))
            q = ("select p.session_id, p.time_created, p.data, m.data from part p join message m on m.id = p.message_id")
            for sid, t, pdata, mdata in con.execute(q):
                try:
                    if json.loads(mdata).get("role") != "user":
                        continue
                    pd = json.loads(pdata)
                except ValueError:
                    continue
                if pd.get("type") == "text" and pd.get("text") and not pd.get("synthetic") and not NOISE.match(pd["text"]):
                    seen.add(pd.get("id"))
                    yield "opencode", dirs.get(sid, ""), _ts(t), pd["text"], sid
        except sqlite3.Error:
            pass
    store = base / "storage"
    if (store / "message").is_dir():
        dirs = {}
        for f in (store / "session").glob("*/*.json"):
            try:
                d = json.loads(f.read_text())
                dirs[d["id"]] = d.get("directory", "")
            except (OSError, ValueError, KeyError):
                continue
        for f in (store / "message").glob("*/*.json"):
            try:
                m = json.loads(f.read_text())
            except (OSError, ValueError):
                continue
            if m.get("role") != "user":
                continue
            for pf in (store / "part" / m["id"]).glob("*.json"):
                try:
                    p = json.loads(pf.read_text())
                except (OSError, ValueError):
                    continue
                if p.get("id") in seen or p.get("type") != "text" or p.get("synthetic") or not p.get("text"):
                    continue
                yield "opencode", dirs.get(m.get("sessionID"), ""), _ts((m.get("time") or {}).get("created")), p["text"], m.get("sessionID")


def from_gemini():
    # Gemini CLI keeps per-project logs under ~/.gemini/tmp/<hash>/ (logs.json, chats/*.json). Best effort.
    for f in (HOME / ".gemini" / "tmp").rglob("*.json"):
        try:
            d = json.loads(f.read_text(errors="replace"))
        except (OSError, ValueError):
            continue
        items = d if isinstance(d, list) else d.get("messages", []) if isinstance(d, dict) else []
        for m in items:
            if isinstance(m, dict) and m.get("type") == "user":
                t = m.get("message") or m.get("content")
                if isinstance(t, list):
                    t = " ".join(x.get("text", "") for x in t if isinstance(x, dict))
                if isinstance(t, str) and t.strip():
                    yield "gemini", "", _ts(m.get("timestamp")), t, m.get("sessionId") or str(f)


def from_aider(repos: list[Path]):
    for r in repos:
        f = r / ".aider.input.history"
        if not f.exists():
            continue
        day = ""
        for line in f.open(errors="replace"):
            if line.startswith("# "):
                day = line[2:12]
            elif line.startswith("+") and len(line) > 2:
                yield "aider", str(r), day, line[1:], None


def from_shell():
    for f in (HOME / ".bash_history", HOME / ".zsh_history", HOME / ".local/share/fish/fish_history"):
        if not f.exists():
            continue
        for line in f.open(errors="replace"):
            line = line.strip()
            if f.name == "fish_history":
                if not line.startswith("- cmd: "):
                    continue
                line = line[7:]
            line = re.sub(r"^: \d+:\d+;", "", line)
            if line and not line.startswith("#"):
                yield "shell", "", "", line, None


def cluster(asks: list[tuple], min_size: int = 3) -> list[dict]:
    """Greedy grouping by shared content words (Jaccard >= 0.34 against the cluster's top words)."""
    df = collections.Counter(w for _, _, _, t in asks for w in set(tokens(t[:300])))
    clusters, index = [], collections.defaultdict(set)
    for a in asks:
        toks = set(tokens(a[3][:300]))
        if len(toks) < 2:
            continue
        key = set(sorted(toks, key=lambda w: (df[w] == 1, -df[w]))[:8])
        best, score = None, 0.0
        for ci in set().union(*(index[w] for w in key)) if key else ():
            c = clusters[ci]
            j = len(key & c["core"]) / len(key | c["core"])
            if j > score:
                best, score = ci, j
        if best is not None and score >= 0.34:
            c = clusters[best]
            c["items"].append(a)
            c["words"].update(toks)
            c["core"] = {w for w, _ in c["words"].most_common(8)}
        else:
            clusters.append({"items": [a], "words": collections.Counter(toks), "core": key})
            best = len(clusters) - 1
        for w in clusters[best]["core"]:
            index[w].add(best)
    out = []
    for c in clusters:
        if len(c["items"]) < min_size:
            continue
        items = c["items"]
        days = sorted(d for _, _, d, _ in items if d)
        projects = collections.Counter(Path(p).name for _, p, _, _ in items if p)
        out.append({"n": len(items), "words": [w for w, _ in c["words"].most_common(6)],
                    "sources": dict(collections.Counter(s for s, _, _, _ in items)),
                    "projects": projects.most_common(5), "first": days[0] if days else "", "last": days[-1] if days else "",
                    "examples": [short(t) for _, _, _, t in items[:: max(1, len(items) // 3)][:3]]})
    return sorted(out, key=lambda c: (-len(c["projects"]), -c["n"]))


def shell_patterns(cmds: list[str]) -> list[tuple[str, int]]:
    norm = collections.Counter()
    for c in cmds:
        parts = c.split()
        if not parts or parts[0] in ("ls", "cd", "pwd", "clear", "exit", "history", "cat", "less", "vim", "nano", "code"):
            continue
        norm[" ".join(parts[:3 if parts[0] in ("git", "docker", "npm", "uv", "gh", "kubectl", "systemctl") else 2])] += 1
    return [(k, n) for k, n in norm.most_common(25) if n >= 5]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repos", nargs="*", default=[], help="repo folders to read")
    ap.add_argument("--all-repos", action="store_true", help=f"every git repo under ~/{{{','.join(REPO_ROOTS)}}}")
    ap.add_argument("--sessions", default="none", help=f"none, all, or a list of: {','.join(SOURCES)}")
    ap.add_argument("--since", type=int, default=180, help="days back (default 180)")
    ap.add_argument("--project-filter", default="", help="only sessions whose folder contains this text")
    ap.add_argument("--out", default="factory/harvest.md")
    ap.add_argument("--max-asks", type=int, default=400, help="cap on listed requests (default 400)")
    ap.add_argument("--list", action="store_true", help="say what's available, read nothing")
    a = ap.parse_args()

    repos = [Path(r).expanduser().resolve() for r in a.repos] + (find_repos() if a.all_repos else [])
    repos = sorted(set(r for r in repos if (r / ".git").exists()))
    # worktrees and clones of one repo share history: keep one checkout per repo (a main checkout if present)
    by_common = {}
    for r in repos:
        # clones share their first commit; worktrees share it too
        g = (subprocess.run(["git", "-C", str(r), "rev-list", "--max-parents=0", "HEAD"],
                            capture_output=True, text=True).stdout.split() or [str(r)])[-1]
        if g not in by_common or (r / ".git").is_dir():
            by_common[g] = r
    repos = sorted(by_common.values())
    srcs = SOURCES if a.sessions == "all" else [] if a.sessions == "none" else a.sessions.split(",")

    if a.list:
        print("repos found:" if a.all_repos else "repos given:", len(repos))
        for r in (repos if a.all_repos else repos)[:60]:
            print("  ", r)
        checks = {"claude": HOME / ".claude/projects", "codex": HOME / ".codex/history.jsonl",
                  "opencode": HOME / ".local/share/opencode", "gemini": HOME / ".gemini/tmp",
                  "shell": HOME / ".bash_history"}
        for s, p in checks.items():
            print(f"session source {s:9} {'found' if p.exists() else 'not found'}  ({p})")
        print("session source aider     per repo (.aider.input.history)")
        return 0

    cutoff = (dt.date.today() - dt.timedelta(days=a.since)).isoformat()
    readers = {"claude": from_claude, "codex": from_codex, "opencode": from_opencode, "gemini": from_gemini,
               "aider": lambda: from_aider(repos), "shell": from_shell}
    asks, shell, counts, started = [], [], collections.Counter(), set()
    for s in srcs:
        if s not in readers:
            print(f"unknown session source {s}; known: {', '.join(SOURCES)}", file=sys.stderr)
            continue
        for src, cwd, day, text, sid in readers[s]():
            if s == "shell":
                shell.append(text)
                counts[s] += 1
                continue
            if day and day < cutoff:
                continue
            if a.project_filter and a.project_filter not in (cwd or ""):
                continue
            # a unit of work is what a session was started for: its first request, or any long, task-sized one.
            # Short follow-ups ("push both", "go for it") are steering, not new work.
            first = sid is None or (src, sid) not in started
            if sid is not None:
                started.add((src, sid))
            if not (first or len(tokens(text)) >= 12) or len(tokens(text)) < 4:
                continue
            asks.append((src, cwd, day, text))
            counts[s] += 1

    repo_data = [harvest_repo(r, a.since) for r in repos]
    cross = collections.defaultdict(set)
    for rd in repo_data:
        for k, _ in rd["shapes"]:
            cross[k].add(Path(rd["repo"]).name)
    L = [f"# Harvest: work that repeats", "",
         f"Read on {dt.date.today()}, last {a.since} days. {len(repos)} repo(s); sessions: "
         + (", ".join(f"{k} {v}" for k, v in counts.items()) or "none") + ".",
         "Local and read-only. Examples are truncated and redacted (keys, tokens, emails); check before sharing this file.", ""]
    # prompts a script sends (cron jobs, agent-to-agent) repeat the same opening; they are already a line
    def opening(t):
        return re.sub(r"[0-9a-f]{6,}|\d+", "#", t.strip().lower())[:40]
    opens = collections.Counter(opening(t) for _, _, _, t in asks)
    machine = [x for x in asks if opens[opening(x[3])] >= 10]
    human = [x for x in asks if opens[opening(x[3])] < 10]
    if machine:
        L += ["## Already automated", "", "Requests that open the same way 10+ times were almost certainly sent by a script or another agent: "
              "something here already runs as a line. Check it has a gate, a ledger and a governor.", ""]
        groups = collections.defaultdict(list)
        for x in machine:
            groups[opening(x[3])].append(x)
        for k, xs in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:12]:
            days = sorted(d for _, _, d, _ in xs if d)
            L.append(f"- {len(xs)}× via {', '.join(sorted(set(s for s, _, _, _ in xs)))} ({days[0] if days else ''} → {days[-1] if days else ''}): “{short(xs[0][3], 110)}”")
        L.append("")
    asks = human
    if asks:
        L += ["## What you keep asking agents to do", "",
              "Clusters of similar requests, most cross-project first. Same words don't always mean same work: read the examples.", ""]
        for c in cluster(asks, min_size=2)[:40]:
            proj = ", ".join(f"{p} ({n})" for p, n in c["projects"]) or "-"
            L += [f"### {c['n']}× · {' '.join(c['words'])}",
                  f"- sources: {', '.join(f'{k} {v}' for k, v in c['sources'].items())} · {c['first']} → {c['last']}",
                  f"- projects: {proj}"] + [f"- e.g. “{e}”" for e in c["examples"]] + [""]
    if asks:
        L += ["## Every session-starting request, by project", "",
              "Newest first, truncated. Group these by meaning: the same work is often worded differently each time.", ""]
        byp = collections.defaultdict(list)
        for x in asks:
            byp[Path(x[1]).name if x[1] else "(no folder)"].append(x)
        budget = a.max_asks
        for proj, xs in sorted(byp.items(), key=lambda kv: -len(kv[1])):
            if budget <= 0:
                L.append(f"- … {sum(len(v) for v in byp.values()) - a.max_asks} more not shown (raise --max-asks)")
                break
            xs = sorted(xs, key=lambda x: x[2], reverse=True)[:max(3, min(len(xs), budget))]
            L.append(f"### {proj} · {len(byp[proj])}")
            L += [f"- {d} {s}: {short(t, 110)}" for s, _, d, t in xs]
            L.append("")
            budget -= len(xs)
    if repo_data:
        multi = sorted(((k, v) for k, v in cross.items() if len(v) >= 2), key=lambda kv: -len(kv[1]))
        if multi:
            L += ["## Commit shapes seen in several repos", ""] + [f"- **{k}** in {len(v)} repos: {', '.join(sorted(v))}" for k, v in multi[:20]] + [""]
        L += ["## Per repo", ""]
        for rd in sorted(repo_data, key=lambda r: -r["commits"]):
            if not rd["commits"]:
                continue
            L += [f"### {Path(rd['repo']).name} · {rd['commits']} commits", f"- path: {rd['repo']}"]
            for k, v in rd["shapes"][:6]:
                L.append(f"- {len(v)}× **{k}** ({v[-1][0]} → {v[0][0]}), e.g. “{short(v[0][1], 90)}”")
            if rd["families"]:
                L.append("- new files that keep appearing: " + ", ".join(f"{k} ({n})" for k, n in rd["families"][:5]))
            L.append("- most-touched folders: " + ", ".join(f"{k} ({n})" for k, n in rd["dirs"][:5]))
            L.append("")
    if shell:
        L += ["## Shell commands you repeat", ""] + [f"- {n}× `{redact(k)}`" for k, n in shell_patterns(shell)] + [""]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n")
    print(f"wrote {out} ({len(L)} lines): {len(repos)} repos, " + (", ".join(f"{k} {v}" for k, v in counts.items()) or "no sessions"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
