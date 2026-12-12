#!/bin/sh
# Install the Factory Factory skill for every agent harness found on this machine.
#
#   curl -fsSL https://raw.githubusercontent.com/d43pan/factory-factory/main/install.sh | sh
#   sh install.sh --only claude,codex      # just these
#   sh install.sh --project                # into ./.agents/skills and ./.claude/skills of this repo
#   sh install.sh --from ./plugin/skills/factory-factory   # from a local checkout instead of the release
#   sh install.sh --uninstall
#
# Where it installs (each only if that harness is present, except the shared folder):
#   ~/.agents/skills/        shared folder from the agentskills.io convention, read by several clients
#   ~/.claude/skills/        Claude Code
#   ~/.codex/skills/         Codex CLI
#   ~/.config/opencode/skills/  OpenCode
# Any other client that reads ~/.agents/skills (or its own skills folder: copy the folder there) works too.
# Claude Code users can instead: /plugin install factory-factory --marketplace d43pan/factory-factory
set -eu

ZIP_URL="https://github.com/d43pan/factory-factory/releases/download/skill-latest/factory-factory-skill.zip"
NAME="factory-factory"
ONLY=""; PROJECT=0; FROM=""; UNINSTALL=0
while [ $# -gt 0 ]; do
  case "$1" in
    --only) ONLY="$2"; shift 2 ;;
    --project) PROJECT=1; shift ;;
    --from) FROM="$2"; shift 2 ;;
    --uninstall) UNINSTALL=1; shift ;;
    -h|--help) sed -n '2,17p' "$0" 2>/dev/null || true; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

want() { [ -z "$ONLY" ] && return 0; case ",$ONLY," in *",$1,"*) return 0 ;; *) return 1 ;; esac; }

TARGETS=""
if [ "$PROJECT" = 1 ]; then
  TARGETS="$PWD/.agents/skills $PWD/.claude/skills"
else
  want agents && TARGETS="$TARGETS $HOME/.agents/skills"
  want claude && [ -d "$HOME/.claude" ] && TARGETS="$TARGETS $HOME/.claude/skills"
  want codex && [ -d "$HOME/.codex" ] && TARGETS="$TARGETS $HOME/.codex/skills"
  want opencode && [ -d "$HOME/.config/opencode" ] && TARGETS="$TARGETS $HOME/.config/opencode/skills"
fi

if [ "$UNINSTALL" = 1 ]; then
  for t in $TARGETS; do
    if [ -f "$t/$NAME/SKILL.md" ]; then rm -rf "${t:?}/$NAME"; echo "removed $t/$NAME"; fi
  done
  exit 0
fi

command -v python3 >/dev/null || { echo "needs python3 (the skill's scripts use it too)" >&2; exit 1; }
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
if [ -n "$FROM" ]; then
  SRC="$FROM"
else
  echo "downloading the skill…"
  curl -fsSL "$ZIP_URL" -o "$TMP/skill.zip"
  python3 -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "$TMP/skill.zip" "$TMP/x"
  SRC="$TMP/x/$NAME"
fi
[ -f "$SRC/SKILL.md" ] || { echo "no SKILL.md in $SRC" >&2; exit 1; }

for t in $TARGETS; do
  mkdir -p "$t"
  if [ -e "$t/$NAME" ] && [ ! -f "$t/$NAME/SKILL.md" ]; then
    echo "skipped $t/$NAME: something else is there"; continue
  fi
  rm -rf "${t:?}/$NAME"
  cp -R "$SRC" "$t/$NAME"
  echo "installed $t/$NAME"
done
echo
echo "Start a new session in your agent and ask, for example:"
echo "  \"look at everything I've done, turn the recurring parts into a factory, and find how others do it\""
