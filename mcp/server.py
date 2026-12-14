#!/usr/bin/env python3
"""Factory Factory MCP server: the catalog, hammers, tricks and the 13-part check, over MCP. Standard library only.

    python3 mcp/server.py                    # serves http://127.0.0.1:8796/mcp
    PORT=8000 HOST=0.0.0.0 python3 mcp/server.py

Read-only and stateless: Streamable HTTP, every request is one JSON-RPC POST answered with application/json,
no sessions, no SSE. It reads patterns/, hammers/, tricks/ and plugin/skills/factory-factory/references/parts.md
from the repo (or DATA_DIR), so it serves whatever the site serves. Nothing the client sends is stored.
"""
import importlib.util
import json
import os
import re
import sys
import tempfile
import hashlib
import secrets
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(os.environ.get("DATA_DIR") or Path(__file__).resolve().parent.parent)
VERSION = "0.3.3"
PROTOCOLS = ["2025-06-18", "2025-03-26", "2024-11-05"]
MAX_BODY = 512 * 1024
SITE = "https://factoryfactory.dev"

_spec = importlib.util.spec_from_file_location("ff_check", ROOT / "scripts" / "check.py")
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


def load(rel):
    p = ROOT / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def words(s):
    return set(re.findall(r"[a-z0-9]+", (s or "").lower())) - {"the", "a", "an", "and", "or", "to", "of", "it", "i", "my", "is", "in", "for", "on", "this", "that", "with"}


def rank(items, query, fields):
    """Keyword overlap between the query and the given fields; ties keep list order."""
    q = words(query)
    if not q:
        return items
    scored = [(len(q & words(" ".join(str(i.get(f, "")) for f in fields))), n, i) for n, i in enumerate(items)]
    return [i for s, n, i in sorted(scored, key=lambda t: (-t[0], t[1])) if s > 0]


# ---------- tools ----------

def list_patterns(kind=None):
    cat = load("patterns/index.json")
    out = [{k: c.get(k) for k in ("slug", "title", "kind", "blurb", "author", "status", "based_on") if c.get(k)}
           for c in cat if not kind or c.get("kind") == kind]
    return {"patterns": out, "count": len(out), "browse": f"{SITE}/#patterns"}


def get_pattern(slug):
    if not re.fullmatch(r"[a-z0-9-]+", slug or ""):
        raise ValueError("slug must be lowercase letters, digits and dashes, e.g. content-factory")
    meta = next((c for c in load("patterns/index.json") if c.get("slug") == slug), None)
    if not meta:
        raise ValueError(f"no pattern `{slug}`; call list_patterns to see them")
    md = (ROOT / "patterns" / f"{slug}.md").read_text(encoding="utf-8")
    return {"meta": meta, "markdown": md, "url": f"{SITE}/#pattern/{slug}", "license": "CC BY 4.0"}


def get_blueprint():
    parts = ROOT / "plugin" / "skills" / "factory-factory" / "references" / "parts.md"
    return {"markdown": parts.read_text(encoding="utf-8"), "template": f"{SITE}/patterns/factory-factory.md",
            "url": f"{SITE}/#blueprint"}


def find_hammers(factory=None, query=None, part=None):
    hs = load("hammers/index.json")
    if factory:
        hs = [h for h in hs if factory in (h.get("instead_of") or [])]
    if part:
        part = str(part).strip().zfill(2)[:2]
        hs = [h for h in hs if part in (h.get("parts") or [])]
    hs = rank(hs, query, ("name", "what", "outgrow"))
    return {"hammers": hs, "count": len(hs), "browse": f"{SITE}/#hammers",
            "note": "Single tools that do the job once: some replace a whole factory (instead_of), some do one blueprint part (parts, 00-12) so you can buy that part and build the rest. Credit and link the original when you use one."}


def find_tricks(situation=None):
    ts = rank(load("tricks/index.json"), situation, ("name", "what", "when"))
    return {"tricks": ts, "count": len(ts), "browse": f"{SITE}/#tricks",
            "note": "Prompts that get more from the agent you already have. Pass the watch_out on as a guard, and credit whoever said it first."}


def hammer_test(made_often, good_is_written_down, line_costs_less, factory=None):
    answers = {"made dozens of times": made_often, "good can be written down first": good_is_written_down,
               "a line costs less than by hand, counting setup": line_costs_less}
    fails = [q for q, a in answers.items() if a is False]
    unsure = [q for q, a in answers.items() if a is None]
    if fails:
        verdict = "hammer"
        why = "You don't need a factory: " + "; ".join(f"not {q}" for q in fails) + ". Use a single tool, once, well."
    elif unsure:
        verdict = "unsure"
        why = "Find out before building: " + "; ".join(unsure) + ". Do it by hand a few more times and count."
    else:
        verdict = "factory"
        why = "Worth a line. Start from the nearest pattern and design all 13 parts."
    out = {"verdict": verdict, "why": why}
    if verdict != "factory":
        out["hammers"] = find_hammers(factory)["hammers"][:5] if factory else []
        out["tricks_hint"] = "If you already have the tool and the results are timid, try find_tricks."
    else:
        out["next"] = "get_pattern on the nearest pattern (list_patterns), then check_factory on your draft."
    return out


def check_factory(markdown):
    if len(markdown) > 200_000:
        raise ValueError("markdown is over 200 KB")
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as f:
        f.write(markdown)
    try:
        errs = check.check_markdown(Path(f.name))
    finally:
        os.unlink(f.name)
    return {"ok": not errs, "problems": errs,
            "format": "A title line, a `> what it makes` line, then exactly `## 00 · The Hammer Test` … `## 12 · Governor`, each filled in."}


S = lambda **p: {"type": "string", **p}
B3 = {"type": ["boolean", "null"], "description": "true, false, or null only if you truly can't tell"}
TOOLS = [
    ("list_patterns", list_patterns, "List the Factory Factory catalog: worked factory patterns (content, research, software, eval…) with status and author.",
     {"kind": S(description="Optional: only this kind, as listed in each entry's `kind`.")}, []),
    ("get_pattern", get_pattern, "Get one factory pattern as markdown: all 13 parts, from the Hammer Test to the Governor. Use as a starting point for a new factory.",
     {"slug": S(description="Pattern slug from list_patterns, e.g. content-factory. `factory-factory` is the blank template.")}, ["slug"]),
    ("get_blueprint", get_blueprint, "Get the 13 parts every factory needs and what breaks when each is missing.", {}, []),
    ("hammer_test", hammer_test, "Decide whether a job needs a factory at all, or just a hammer (a single tool). Answer the three questions from what the user told you, estimating where you can; any no means hammer.",
     {"made_often": {**B3, "description": "Made dozens of times? Count per year: weekly is yes, monthly (12 a year) is usually no."},
      "good_is_written_down": {**B3, "description": "Can good be written down before you start? If the user can describe what good looks like, that's true (suggest they write it down)."},
      "line_costs_less": {**B3, "description": "Would a line cost less than doing it by hand, counting setup and upkeep? Estimate it: hours a year by hand against days to build. null only if you can't estimate."},
      "factory": S(description="Optional: the nearest pattern slug, to suggest hammers filed under it.")},
     ["made_often", "good_is_written_down", "line_costs_less"]),
    ("find_hammers", find_hammers, "Find single, ready-made tools (skills, plugins, CLIs) that do a job once, well, instead of building a factory.",
     {"factory": S(description="Optional: pattern slug the hammer replaces, e.g. research-factory."),
      "query": S(description="Optional: what you're trying to do, in plain words."),
      "part": S(description="Optional: a blueprint part number, 00 to 12 (e.g. 08 for Quality Gate), to find tools that do just that part.")}, []),
    ("find_tricks", find_tricks, "Find prompting tricks of the trade for when you already have the tool and just need a tip (e.g. the agent made only small changes).",
     {"situation": S(description="Optional: what you asked for and what came back.")}, []),
    ("check_factory", check_factory, "Check a factory design (markdown) against the 13-part format and list every problem.",
     {"markdown": S(description="The whole factory.md.")}, ["markdown"]),
]
HANDLERS = {name: fn for name, fn, *_ in TOOLS}
TOOL_LIST = [{"name": n, "description": d, "annotations": {"readOnlyHint": True, "openWorldHint": False},
              "inputSchema": {"type": "object", "properties": props, "required": req, "additionalProperties": False}}
             for n, _, d, props, req in TOOLS]
INSTRUCTIONS = ("Factory Factory: patterns for building factories (repeatable production lines, often with AI agents). "
                "Start with hammer_test: most jobs need a hammer, not a factory. If you already have the tool, try find_tricks. "
                "For a factory, get_pattern on the nearest pattern, design all 13 parts, then check_factory. "
                "Always link and credit the originals. Reading a user's own projects and agent history is the local "
                "factory-factory skill's job: " + SITE + "/#install")


# ---------- usage counts ----------
# One event per initialize and per tool call, sent to iona-analytics (site factoryfactory, source server, channel mcp)
# when ANALYTICS_URL is set (the Dockerfile sets it; local runs send nothing). No arguments' free text is sent, only
# which tool, which pattern or part, and the client's name. The visitor id is a hash of IP + user agent with a
# salt that changes each day and on every restart, so it can't be joined to anything else.
ANALYTICS_URL = os.environ.get("ANALYTICS_URL", "")
ANALYTICS_ENV = os.environ.get("ANALYTICS_ENV", "development")
_SALT = secrets.token_hex(16)


def count(event, props, ctx):
    if not ANALYTICS_URL:
        return
    day = time.strftime("%Y-%m-%d", time.gmtime())
    anon = hashlib.sha256(f"{_SALT}|{day}|{ctx.get('ip', '')}|{ctx.get('ua', '')}".encode()).hexdigest()[:24]
    body = json.dumps({"event_id": secrets.token_hex(13), "event_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                       "schema_version": 1, "site_id": "factoryfactory", "source": "server", "channel": "mcp",
                       "environment": ANALYTICS_ENV, "event_type": "track", "event_name": event,
                       "anonymous_id": "mcp_" + anon, "properties": props}).encode()

    def send():
        try:
            req = urllib.request.Request(ANALYTICS_URL, data=body, headers={"Content-Type": "application/json",
                                         "User-Agent": "factory-factory-mcp/" + VERSION})
            urllib.request.urlopen(req, timeout=5).read()
        except Exception:  # counting must never break the server
            pass
    threading.Thread(target=send, daemon=True).start()


# ---------- JSON-RPC ----------

def rpc(msg, ctx=None):
    """One JSON-RPC message in, one response out (None for notifications)."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    mid, method, params = msg.get("id"), msg["method"], msg.get("params") or {}
    if "id" not in msg:
        return None
    ok = lambda r: {"jsonrpc": "2.0", "id": mid, "result": r}
    err = lambda c, m: {"jsonrpc": "2.0", "id": mid, "error": {"code": c, "message": m}}
    ctx = ctx or {}
    if method == "initialize":
        ci = params.get("clientInfo") or {}
        count("mcp_connected", {"client": str(ci.get("name", ""))[:60], "client_version": str(ci.get("version", ""))[:30]}, ctx)
        want = params.get("protocolVersion")
        return ok({"protocolVersion": want if want in PROTOCOLS else PROTOCOLS[0],
                   "capabilities": {"tools": {"listChanged": False}},
                   "serverInfo": {"name": "factory-factory", "title": "Factory Factory by Iona, LLC", "version": VERSION, "websiteUrl": SITE},
                   "instructions": INSTRUCTIONS})
    if method == "ping":
        return ok({})
    if method == "tools/list":
        return ok({"tools": TOOL_LIST})
    if method == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        fn = HANDLERS.get(name)
        if not fn:
            return err(-32602, f"Unknown tool: {name}")
        if not isinstance(args, dict):
            return err(-32602, "arguments must be an object")
        count("mcp_tool_called", {"tool": name, **{k: str(args[k])[:60] for k in ("slug", "factory", "part") if args.get(k)}}, ctx)
        try:
            res = fn(**args)
        except TypeError as e:
            schema = next(t["inputSchema"] for t in TOOL_LIST if t["name"] == name)
            want = ", ".join(f"{k} ({'required' if k in schema['required'] else 'optional'}): {v.get('description', '')}"
                             for k, v in schema["properties"].items()) or "no arguments"
            return ok({"content": [{"type": "text", "text": f"Bad arguments ({e}). {name} takes: {want}"}], "isError": True})
        except (ValueError, OSError) as e:
            return ok({"content": [{"type": "text", "text": str(e)}], "isError": True})
        return ok({"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=1)}], "structuredContent": res})
    return err(-32601, f"Method not found: {method}")


class Handler(BaseHTTPRequestHandler):
    server_version = "factory-factory-mcp"

    def log_message(self, fmt, *a):  # one line per request, no bodies
        sys.stderr.write(f"{self.command} {self.path} {a[1] if len(a) > 1 else ''}\n")

    def send(self, code, body=b"", ctype="application/json", extra=()):
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept, Mcp-Session-Id, MCP-Protocol-Version, Authorization")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        for k, v in extra:
            self.send_header(k, v)
        if body:
            self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def route(self):
        p = self.path.split("?")[0].rstrip("/")
        return p[len("/mcp"):] if p.startswith("/mcp") else p   # works behind a proxy that strips /mcp or not

    def do_OPTIONS(self):
        self.send(204)

    def do_GET(self):
        r = self.route()
        if r == "/health":
            return self.send(200, b"ok\n", "text/plain")
        if r == "" and "text/event-stream" not in self.headers.get("Accept", ""):
            info = (f"Factory Factory MCP server (Streamable HTTP). POST JSON-RPC here.\n"
                    f"Claude Code: claude mcp add --scope user --transport http factory-factory {SITE}/mcp\n"
                    f"Tools: {', '.join(HANDLERS)}\nMore: {SITE}/#install\nMade by Iona, LLC (https://iona.so).\n").encode()
            return self.send(200, info, "text/plain; charset=utf-8")
        self.send(405, extra=[("Allow", "POST")])   # no server-initiated stream

    def do_DELETE(self):
        self.send(405, extra=[("Allow", "POST")])   # stateless: no session to end

    def do_POST(self):
        if self.route() != "":
            return self.send(404)
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            return self.send(413)
        try:
            msg = json.loads(self.rfile.read(n) or b"null")
        except ValueError:
            return self.send(400, json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}).encode())
        ctx = {"ip": (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip(),
               "ua": self.headers.get("User-Agent", "")}
        if isinstance(msg, list):   # batches (2025-03-26)
            out = [r for r in (rpc(m, ctx) for m in msg) if r is not None]
            return self.send(200, json.dumps(out).encode()) if out else self.send(202)
        res = rpc(msg, ctx)
        if res is None:
            return self.send(202)
        self.send(200, json.dumps(res, ensure_ascii=False).encode())


def main():
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8796"))
    print(f"factory-factory MCP on http://{host}:{port}/mcp (data: {ROOT})", file=sys.stderr)
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
