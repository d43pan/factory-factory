#!/usr/bin/env python3
"""A small review page for scout candidates, for the tailnet only.

    scout/review_server.py                 # serves http://100.64.0.1:8199/
    REVIEW_BIND=127.0.0.1 REVIEW_PORT=9000 scout/review_server.py

Accept and Reject run `factory_scout.py accept|reject`, one at a time in a worker thread
(both rewrite candidates.jsonl). Publish runs scripts/check.py, commits patterns/ and pushes.
Stdlib only. Binds to the tailnet address, so nothing here is on the public internet.
"""
import html
import json
import os
import queue
import subprocess
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SCOUT = HERE / "factory_scout.py"
DATA = Path(os.environ.get("FACTORY_SCOUT_DATA", "/mnt/storage/data/factory-factory/scout"))
DB = DATA / "candidates.jsonl"
BIND = os.environ.get("REVIEW_BIND", "100.64.0.1")
PORT = int(os.environ.get("REVIEW_PORT", "8199"))
SITE = os.environ.get("REVIEW_SITE", "http://100.64.0.1:8195/")  # the preview site serves the working tree

jobs: dict[str, dict] = {}          # id -> {"what", "state", "out"}
work: queue.Queue = queue.Queue()


def worker() -> None:
    while True:
        key, what, cmd = work.get()
        jobs[key] = {"what": what, "state": "running", "out": "", "at": time.time()}
        try:
            r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=900)
            jobs[key].update(state="done" if r.returncode == 0 else "failed",
                             out=(r.stdout + r.stderr).strip()[-3000:])
        except subprocess.SubprocessError as e:
            jobs[key].update(state="failed", out=str(e))
        work.task_done()


def rows() -> list[dict]:
    if not DB.exists():
        return []
    return [json.loads(l) for l in DB.read_text().splitlines() if l.strip()]


def unpublished() -> list[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--", "patterns/", "hammers/"], cwd=REPO, capture_output=True, text=True)
    return [l[3:] for l in r.stdout.splitlines()]


def publish() -> tuple[bool, str]:
    files = unpublished()
    if not files:
        return False, "Nothing to publish."
    chk = subprocess.run(["python3", "-I", "scripts/check.py"], cwd=REPO, capture_output=True, text=True)
    if chk.returncode:
        return False, "check.py failed, nothing committed:\n" + chk.stdout + chk.stderr
    slugs = sorted({Path(f).stem for f in files if f.endswith("-factory.md")})
    closes = [f"Closes #{r['issue']}" for r in rows() if r.get("issue") and r.get("pattern") in slugs]
    what = ", ".join(slugs) or ("hammers" if any(f.startswith("hammers/") for f in files) else "catalog changes")
    msg = f"patterns: add {what} (scout, reviewed)" + ("\n\n" + "\n".join(closes) if closes else "") + "\n\nAssisted-by: Factory Factory scout (deepseek-v4.1-flash)"
    steps = [["python3", "scripts/build_skill.py", "--worktree"],  # the installable skill ships the same catalog
             ["git", "add", "--", "patterns/", "hammers/", "plugin/skills/factory-factory/patterns/"],
             ["git", "commit", "-q", "-m", msg], ["git", "push", "-q"]]
    out = []
    for s in steps:
        r = subprocess.run(s, cwd=REPO, capture_output=True, text=True, timeout=120)
        out.append((r.stdout + r.stderr).strip())
        if r.returncode:
            return False, f"{' '.join(s[:2])} failed:\n" + "\n".join(out)
    return True, f"Published {what}. factoryfactory.dev redeploys in under a minute."


E = html.escape
CSS = """
body{font:15px/1.45 system-ui,sans-serif;margin:0;background:#f7f4ec;color:#10243b}
header{background:#123a63;color:#fff;padding:14px 16px;position:sticky;top:0;z-index:2}
header h1{margin:0;font-size:18px} header p{margin:4px 0 0;font-size:13px;opacity:.85}
header a{color:#f5c518}
main{max-width:760px;margin:0 auto;padding:12px}
.card{background:#fff;border:1px solid #c9d3de;border-radius:8px;padding:12px 14px;margin:0 0 12px}
.card h2{font-size:16px;margin:0 0 4px;word-break:break-word} .card h2 a{color:#123a63}
.meta{font-size:12.5px;color:#4b5d70;margin-bottom:6px}
.tag{display:inline-block;font-size:11.5px;padding:1px 7px;border-radius:9px;background:#e6edf4;margin-right:4px}
.tag.new{background:#f5c518} .tag.src{background:#123a63;color:#fff}
.why{color:#4b5d70;font-size:13.5px}
form{display:inline} .row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;align-items:center}
button{font:inherit;font-size:14px;padding:8px 14px;border-radius:6px;border:1px solid #123a63;background:#fff;color:#123a63}
button.ok{background:#123a63;color:#fff} button.no{border-color:#b33;color:#b33}
input[type=text]{font:inherit;font-size:14px;padding:7px;border:1px solid #c9d3de;border-radius:6px;width:11em}
details{margin-top:6px;font-size:13px} pre{white-space:pre-wrap;font-size:12px;background:#f2f4f7;padding:8px;border-radius:6px}
.bar{background:#fff7d1;border:1px solid #e3c94a;border-radius:8px;padding:10px 14px;margin:0 0 12px}
nav a{margin-right:12px;color:#123a63}
.became{border-top:2px dashed #f5c518;margin-top:10px;padding-top:8px} .became h3{margin:2px 0;font-size:17px}
.became .row a{margin-right:14px;color:#123a63}
"""


def page(body: str, refresh: bool = False) -> bytes:
    head = '<meta http-equiv="refresh" content="4">' if refresh else ""
    return (f"<!DOCTYPE html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"{head}<title>Scout review</title><style>{CSS}</style></head><body>{body}</body></html>").encode()


def became(slug: str, au: dict | None = None) -> str:
    """What an accepted link turned into: the pattern's catalog entry, how much was guessed, live or not."""
    try:
        entry = next((c for c in json.loads((REPO / "patterns" / "index.json").read_text()) if c["slug"] == slug), None)
        md = (REPO / "patterns" / f"{slug}.md").read_text()
    except (OSError, ValueError):
        return f"<div class=became><b>became:</b> {E(slug)} (the pattern file is missing)</div>"
    guessed = md.count("(suggested)")
    live = not any(f.endswith(f"{slug}.md") for f in unpublished())
    where = "live on GitHub Pages" if live else "draft, not published yet"
    return (f"<div class=became><div class=meta>became ↓ · {E(where)}</div>"
            f"<h3><a href='{E(SITE)}#pattern/{E(slug)}'>{E(entry['title'] if entry else slug)}</a></h3>"
            f"<p>{E(entry['blurb'] if entry else '')}</p>"
            + (f"<div class=meta>Source check: <b>{au.get('kept')}/25 facts kept</b>, {au.get('blurred')} blurred, "
               f"{au.get('lost')} lost, {au.get('wrong')} wrong · {md.count('](https://github.com/')} links into the source"
               f" · {au.get('copied_runs', 0)} word-for-word runs</div>" if au and au.get('kept') is not None else "")
            + f"<div class=meta>{guessed} points marked “(suggested)”, i.e. not from the source · based on "
            f"{E((entry or {}).get('based_on') or '-')}</div>"
            f"<div class=row><a href='{E(SITE)}#pattern/{E(slug)}'>Read it on the site →</a>"
            f"<a href='/raw/{E(slug)}'>Raw markdown</a></div></div>")


def card(r: dict, actions: bool = True) -> str:
    v = r.get("verdict") or {}
    stars = f" · ★{r['stars']}" if r.get("stars") else ""
    tags = f"<span class='tag src'>{E(r.get('source', ''))}</span>"
    if v.get("novel"):
        tags += "<span class='tag new'>novel</span>"
    if v.get("nearest"):
        tags += f"<span class='tag'>near {E(v['nearest'])}</span>"
    if r.get("original"):
        tags += f"<a class='tag' href='{E(r['original'])}' target=_blank rel=noopener>original post</a>"
    if r.get("suggested_by"):
        tags += f"<a class='tag new' href='{E(r.get('issue_url', ''))}' target=_blank rel=noopener>suggested by @{E(r['suggested_by'])} · #{E(str(r.get('issue', '')))}</a>"
    tags += f"<span class='tag'>detail {E(str(v.get('detail', '?')))}/5</span><span class='tag'>conf {E(str(v.get('confidence', '?')))}</span>"
    job = jobs.get(r["id"])
    status = ""
    if job:
        status = f"<div class='bar'><b>{E(job['what'])}: {E(job['state'])}</b>" + \
                 (f"<details {'open' if job['state'] == 'failed' else ''}><summary>output</summary><pre>{E(job['out'])}</pre></details>" if job["out"] else "") + "</div>"
    btns = ""
    if actions and not (job and job["state"] == "running"):
        rid = E(r["id"])
        btns = (f"<div class=row><form method=post action='/accept'><input type=hidden name=id value='{rid}'>"
                f"<input type=text name=slug placeholder='slug (optional)'><button class=ok>Accept</button></form>"
                f"<form method=post action='/reject'><input type=hidden name=id value='{rid}'>"
                f"<input type=text name=why placeholder='why (optional)'><button class=no>Reject</button></form></div>")
    if r.get("pattern"):
        btns += became(r["pattern"], r.get("audit"))
    return (f"<div class=card id='c{E(r['id'])}'><h2><a href='{E(r['url'])}' target=_blank rel=noopener>{E(r.get('title') or r['url'])}</a></h2>"
            f"<div class=meta>{E(r.get('credit', ''))} · {E(r.get('date', ''))}{stars}</div><div>{tags}</div>"
            f"<p><b>{E(v.get('product') or '')}</b><br>{E(v.get('summary') or '')}</p><p class=why>{E(v.get('why') or '')}</p>"
            f"<details><summary>source text</summary><pre>{E(r.get('text', '')[:4000])}</pre></details>{status}{btns}</div>")


def hammer_card(r: dict) -> str:
    h = (r.get("verdict") or {}).get("hammer") or {}
    rid = E(r["id"])
    job = jobs.get(r["id"])
    state = f"<p class=meta><b>{E(job['what'])}: {E(job['state'])}</b></p>" if job else ""
    return (f"<div class=card id='c{rid}'><h2><a href='{E(r['url'])}' rel=noopener>{E(h.get('name', r['title']))}</a></h2>"
            f"<div class=meta><span class='tag src'>{E(r.get('source', ''))}</span>instead of <b>{E(str(h.get('instead_of')))}</b> · "
            f"strength {E(str(h.get('strength', '?')))}/3 · by {E(r.get('credit') or '')}</div>"
            f"<p>{E(h.get('what', ''))}</p><p class=why>Outgrow it when: {E(h.get('outgrow', ''))}</p>{state}"
            f"<div class=row><form method=post action='/hammer-accept'><input type=hidden name=id value='{rid}'><button class=ok>Add to hammers</button></form>"
            f"<form method=post action='/hammer-reject'><input type=hidden name=id value='{rid}'><button class=no>Not a hammer</button></form></div></div>")


class H(BaseHTTPRequestHandler):
    def send(self, body: bytes, code: int = 200) -> None:
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def redirect(self, to: str) -> None:
        self.send_response(303)
        self.send_header("Location", to)
        self.end_headers()

    def do_GET(self) -> None:
        u = urllib.parse.urlparse(self.path)
        view = urllib.parse.parse_qs(u.query).get("view", ["candidates"])[0]
        if u.path.startswith("/raw/"):
            slug = "".join(ch for ch in u.path[5:] if ch.isalnum() or ch == "-")
            f = REPO / "patterns" / f"{slug}.md"
            if slug.endswith("-factory") and f.exists():
                b = f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                return self.wfile.write(b)
        if u.path != "/":
            return self.send(page("<main>Not found</main>"), 404)
        all_rows = rows()
        groups = {"candidates": [r for r in all_rows if r.get("status") == "candidate"],
                  "accepted": [r for r in all_rows if r.get("status") == "accepted"],
                  "rejected": [r for r in all_rows if r.get("status") == "rejected"],
                  "hammers": [r for r in all_rows if r.get("hammer_status") == "new"]}
        shown = sorted(groups[view], key=lambda r: r.get("decided", ""), reverse=True) if view in ("accepted", "rejected") else sorted(groups["candidates"],
                       key=lambda r: ((r.get("verdict") or {}).get("novel", False), (r.get("verdict") or {}).get("detail", 0),
                                      r.get("stars", 0)), reverse=True)
        pend = unpublished()
        bar = ""
        if pend:
            bar = (f"<div class=bar><b>Accepted, not published:</b> {E(', '.join(pend))}<br>"
                   f"<a href='/?view=accepted'>See what they became</a> first. Publishing runs the checker, commits and pushes to GitHub."
                   f"<div class=row><form method=post action='/publish' onsubmit=\"return confirm('Commit and push these patterns to GitHub?')\">"
                   f"<button class=ok>Publish to GitHub</button></form></div></div>")
        msg = urllib.parse.parse_qs(u.query).get("msg", [""])[0]
        if msg:
            bar = f"<div class=bar><pre>{E(msg)}</pre></div>" + bar
        running = any(j["state"] == "running" for j in jobs.values())
        nav = " ".join(f"<a href='/?view={k}'>{'<b>' if k == view else ''}{k} ({len(g)}){'</b>' if k == view else ''}</a>"
                       for k, g in groups.items())
        if view == "hammers":
            shown = sorted(groups["hammers"], key=lambda r: int(((r.get("verdict") or {}).get("hammer") or {}).get("strength", 1)), reverse=True)
        render = hammer_card if view == "hammers" else (lambda r: card(r, actions=(view == "candidates")))
        body = (f"<header><h1>Factory scout · review</h1><p>Accept drafts a pattern on iona-storage (about a minute). "
                f"Nothing goes public until you press Publish.</p></header><main><nav>{nav}</nav><p></p>{bar}"
                + "".join(render(r) for r in shown)
                + ("" if shown else "<p>Nothing here.</p>") + "</main>")
        self.send(page(body, refresh=running))

    def do_POST(self) -> None:
        origin = self.headers.get("Origin") or self.headers.get("Referer") or ""
        if origin and urllib.parse.urlparse(origin).netloc != self.headers.get("Host"):
            return self.send(page("<main>Cross-site request refused.</main>"), 403)
        n = int(self.headers.get("Content-Length") or 0)
        f = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(n).decode()).items()}
        cid = "".join(ch for ch in f.get("id", "") if ch.isalnum())[:16]
        if self.path == "/accept" and cid:
            cmd = [str(SCOUT), "accept", cid]
            slug = "".join(ch for ch in f.get("slug", "").lower() if ch.isalnum() or ch == "-").strip("-")
            if slug:
                cmd += ["--slug", slug]
            jobs[cid] = {"what": "accept", "state": "queued", "out": "", "at": time.time()}
            work.put((cid, "accept", cmd))
            return self.redirect(f"/#c{cid}")
        if self.path == "/reject" and cid:
            cmd = [str(SCOUT), "reject", cid] + (["--why", f["why"][:300]] if f.get("why") else [])
            jobs[cid] = {"what": "reject", "state": "queued", "out": "", "at": time.time()}
            work.put((cid, "reject", cmd))
            return self.redirect("/")
        if self.path in ("/hammer-accept", "/hammer-reject") and cid:
            verb = "--accept" if self.path == "/hammer-accept" else "--reject"
            jobs[cid] = {"what": "hammer " + verb[2:], "state": "queued", "out": "", "at": time.time()}
            work.put((cid, "hammer " + verb[2:], [str(SCOUT), "hammers", cid, verb]))
            return self.redirect("/?view=hammers")
        if self.path == "/publish":
            work.join()  # don't commit while a draft is being written
            ok, out = publish()
            return self.redirect("/?msg=" + urllib.parse.quote(out))
        self.send(page("<main>Bad request</main>"), 400)

    def log_message(self, *a) -> None:
        pass


if __name__ == "__main__":
    threading.Thread(target=worker, daemon=True).start()
    print(f"scout review on http://{BIND}:{PORT}/")
    ThreadingHTTPServer((BIND, PORT), H).serve_forever()
