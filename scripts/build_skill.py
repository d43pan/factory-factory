#!/usr/bin/env python3
"""Keep the installable skill in step with the catalog.

    python3 scripts/build_skill.py          # copy patterns/ and scripts/check.py into the skill
    python3 scripts/build_skill.py --check  # exit 1 if the skill's copies are out of date (CI)
    python3 scripts/build_skill.py --zip    # also write dist/factory-factory-skill.zip (for Claude.ai upload)
    python3 scripts/build_skill.py --worktree  # copy uncommitted patterns too (the review page's Publish uses this)

By default the copies come from the last commit (git HEAD), so unpublished drafts never reach the skill.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugin" / "skills" / "factory-factory"
TRICKS = ROOT / "plugin" / "skills" / "tricks-of-the-trade"
WORKTREE = "--worktree" in sys.argv


def sources() -> dict[str, bytes]:
    """path relative to ROOT -> content, from HEAD (default) or the working tree."""
    if WORKTREE:
        files = [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "patterns").glob("*.md"))]
        files += ["patterns/index.json", "scripts/check.py", "tricks/index.json"]
        return {f: (ROOT / f).read_bytes() for f in files}
    ls = subprocess.run(["git", "ls-tree", "--name-only", "HEAD", "patterns/"], cwd=ROOT,
                        capture_output=True, text=True, check=True).stdout.split()
    files = [f for f in ls if f.endswith(".md")] + ["patterns/index.json", "scripts/check.py", "tricks/index.json"]
    return {f: subprocess.run(["git", "show", f"HEAD:{f}"], cwd=ROOT, capture_output=True, check=True).stdout
            for f in files}


def target(rel: str) -> Path:
    if rel == "tricks/index.json":
        return TRICKS / "tricks.json"
    return SKILL / ("scripts" if rel.startswith("scripts/") else "patterns") / Path(rel).name


def stale() -> list[str]:
    src = sources()
    out = [str(target(r).relative_to(ROOT)) for r, b in src.items()
           if not target(r).exists() or target(r).read_bytes() != b]
    wanted = {target(r) for r in src}
    out += [f"{p.relative_to(ROOT)} (not in the catalog)" for p in (SKILL / "patterns").glob("*") if p not in wanted]
    return out


def main() -> int:
    if "--check" in sys.argv:
        s = stale()
        for p in s:
            print(f"out of date: {p}")
        if s:
            print("run: python3 scripts/build_skill.py")
        return 1 if s else 0
    (SKILL / "patterns").mkdir(parents=True, exist_ok=True)
    src = sources()
    wanted = {target(r) for r in src}
    for p in (SKILL / "patterns").glob("*"):
        if p not in wanted:
            p.unlink()
    for r, b in src.items():
        target(r).write_bytes(b)
    print(f"skill updated from {'the working tree' if WORKTREE else 'HEAD'}: {len(src)} files")
    if "--zip" in sys.argv:
        dist = ROOT / "dist"
        dist.mkdir(exist_ok=True)
        for d in (SKILL, TRICKS):   # one zip per skill: Claude.ai takes one skill per upload
            z = dist / f"{d.name}-skill.zip"
            with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
                for f in sorted(d.rglob("*")):
                    if f.is_file() and "__pycache__" not in f.parts:
                        zf.write(f, Path(d.name) / f.relative_to(d))
            print(f"wrote {z.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
