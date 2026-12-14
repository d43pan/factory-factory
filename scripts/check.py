#!/usr/bin/env python3
"""Check every pattern against the Factory Factory format. Standard library only.

Run from the repo root: python3 scripts/check.py
Exits non-zero and lists every problem if anything is off.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = ROOT / "patterns"
SECTIONS = [
    ("00", "The Hammer Test"), ("01", "Charter"), ("02", "Raw Materials"), ("03", "Intake"),
    ("04", "Blueprint"), ("05", "Stations"), ("06", "Tooling"), ("07", "Foreman"),
    ("08", "Quality Gate"), ("09", "Shipping Dock"), ("10", "Ledger"), ("11", "Feedback Loop"),
    ("12", "Governor"),
]
STATUSES = {"template", "draft", "field-tested", "in-production", "cautionary"}
FIELDS = ["slug", "title", "kind", "blurb", "author", "status"]
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*-factory$")


def check_markdown(path: Path) -> list[str]:
    errs = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("# "):
        errs.append("first line must be the title: `# Name Factory`")
    if not any(l.startswith("> ") for l in lines[:6]):
        errs.append("needs a one-line `> what it makes` blockquote under the title")
    found = [(m.group(1), m.group(2).strip()) for m in re.finditer(r"^## (\d\d) · (.+)$", text, re.M)]
    if found != SECTIONS:
        want = ", ".join(f"{n} · {t}" for n, t in SECTIONS)
        got = ", ".join(f"{n} · {t}" for n, t in found) or "none"
        errs.append(f"sections must be exactly, in order: {want}\n      found: {got}")
    # every numbered section must have content
    parts = re.split(r"^## \d\d · .+$", text, flags=re.M)[1:]
    for (n, t), body in zip(found, parts):
        body = re.split(r"^(## |---\s*$)", body, flags=re.M)[0]
        if len(body.strip()) < 20:
            errs.append(f"section {n} · {t} is empty or nearly empty")
    if "_TODO_" in text:
        errs.append("still contains _TODO_ placeholders")
    return errs


def check_files(paths: list[str]) -> int:
    """`check.py my-factory.md …`: check single patterns (the 13 parts), without the catalog."""
    bad = 0
    for p in paths:
        errs = check_markdown(Path(p))
        print(f"{p}: " + ("ok" if not errs else f"{len(errs)} problem(s)"))
        for e in errs:
            print(f"  - {e}")
        bad += bool(errs)
    return 1 if bad else 0


HAMMER_FIELDS = ("slug", "name", "url", "credit", "what", "outgrow", "added")
PART_NUMBERS = {f"{n:02d}" for n in range(13)}


def check_hammers(slugs: set) -> dict[str, list[str]]:
    """hammers/index.json: single tools that do the job when the Hammer Test says you don't need a factory."""
    f = PATTERNS.parent / "hammers" / "index.json"
    if not f.exists():
        return {}
    try:
        hammers = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        return {"hammers/index.json": [str(e)]}
    problems, seen = {}, set()
    for i, h in enumerate(hammers):
        errs = [f"missing field `{k}`" for k in HAMMER_FIELDS if not h.get(k)]
        if not h.get("instead_of") and not h.get("parts"):
            errs.append("needs `instead_of` (a pattern it replaces) or `parts` (blueprint parts it does), or both")
        for n in h.get("parts") or []:
            if n not in PART_NUMBERS:
                errs.append(f"parts `{n}` isn't a blueprint part (00 to 12)")
        if h.get("slug") in seen:
            errs.append("duplicate slug")
        seen.add(h.get("slug"))
        if h.get("slug") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", h["slug"]):
            errs.append("slug must be lowercase-with-dashes")
        if h.get("url") and not str(h["url"]).startswith("https://"):
            errs.append("url must be an https:// link to the original")
        for s in h.get("instead_of") or []:
            if s not in slugs:
                errs.append(f"instead_of `{s}` isn't a pattern in the catalog")
        if len(h.get("what", "")) > 240:
            errs.append("what is over 240 characters")
        if errs:
            problems[f"hammers/index.json entry {i + 1} ({h.get('slug', '?')})"] = errs
    return problems


TRICK_FIELDS = ("slug", "name", "prompt", "what", "when", "watch_out", "credit", "url", "added")


def check_tricks() -> dict[str, list[str]]:
    """tricks/index.json: prompts for when you already have the tool and just need a tip."""
    f = PATTERNS.parent / "tricks" / "index.json"
    if not f.exists():
        return {}
    try:
        tricks = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        return {"tricks/index.json": [str(e)]}
    problems, seen = {}, set()
    for i, t in enumerate(tricks):
        errs = [f"missing field `{k}`" for k in TRICK_FIELDS if not t.get(k)]
        if t.get("slug") in seen:
            errs.append("duplicate slug")
        seen.add(t.get("slug"))
        if t.get("slug") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", t["slug"]):
            errs.append("slug must be lowercase-with-dashes")
        if t.get("url") and not str(t["url"]).startswith("https://"):
            errs.append("url must be an https:// link to whoever said it first")
        if errs:
            problems[f"tricks/index.json entry {i + 1} ({t.get('slug', '?')})"] = errs
    return problems


def main() -> int:
    if len(sys.argv) > 1:
        return check_files(sys.argv[1:])
    problems: dict[str, list[str]] = {}
    try:
        catalog = json.loads((PATTERNS / "index.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"patterns/index.json: {e}")
        return 1

    seen = set()
    for i, entry in enumerate(catalog):
        key = f"index.json entry {i + 1} ({entry.get('slug', '?')})"
        errs = [f"missing field `{f}`" for f in FIELDS if not str(entry.get(f, "")).strip()]
        slug = entry.get("slug", "")
        if slug in seen:
            errs.append("duplicate slug")
        seen.add(slug)
        if slug and not SLUG.match(slug):
            errs.append("slug must be lowercase-with-dashes and end in `-factory`")
        if entry.get("status") and entry["status"] not in STATUSES:
            errs.append(f"status must be one of: {', '.join(sorted(STATUSES))}")
        if entry.get("based_on") and entry["based_on"] not in {e.get("slug") for e in catalog}:
            errs.append(f"based_on `{entry['based_on']}` isn't a slug in the catalog")
        if entry.get("source") and not str(entry["source"]).startswith("https://"):
            errs.append("source must be an https:// link to where the factory was described")
        if entry.get("original") and not str(entry["original"]).startswith("https://"):
            errs.append("original must be an https:// link to where the factory was first shared")
        if entry.get("source") and not str(entry.get("credit", "")).strip():
            errs.append("an entry with a source needs `credit`: who described it")
        if len(entry.get("blurb", "")) > 200:
            errs.append("blurb is over 200 characters")
        if slug and not (PATTERNS / f"{slug}.md").exists():
            errs.append(f"no file patterns/{slug}.md")
        if errs:
            problems[key] = errs

    for path in sorted(PATTERNS.glob("*-factory.md")):
        errs = check_markdown(path)
        if path.stem not in seen:
            errs.append("not listed in patterns/index.json")
        if errs:
            problems[f"patterns/{path.name}"] = errs

    problems.update(check_hammers({e.get("slug") for e in catalog}))
    problems.update(check_tricks())

    if problems:
        for where, errs in problems.items():
            print(where)
            for e in errs:
                print(f"  - {e}")
        print(f"\n{sum(len(e) for e in problems.values())} problem(s).")
        return 1
    nh = len(json.loads((PATTERNS.parent / "hammers" / "index.json").read_text())) if (PATTERNS.parent / "hammers" / "index.json").exists() else 0
    print(f"ok: {len(catalog)} patterns, {nh} hammers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
