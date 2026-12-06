#!/usr/bin/env bash
# Install the skills in this repo for Claude Code and OpenCode.
#
#   ./install.sh                  -> ~/.claude/skills   (read by Claude Code AND OpenCode)
#   ./install.sh --opencode       -> ~/.config/opencode/skills   (OpenCode only)
#   ./install.sh --project [DIR]  -> DIR/.claude/skills  (default DIR: current directory)
#   ./install.sh --dir PATH       -> PATH
#   ./install.sh --link           symlink instead of copy (git pull then updates them)
#   ./install.sh --force          replace skills that already exist at the target
#   ./install.sh --list           show the skills and exit
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
TARGET="$HOME/.claude/skills"; LINK=0; FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --opencode) TARGET="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills" ;;
    --project) if [ $# -gt 1 ] && [ "${2#--}" = "$2" ]; then TARGET="$2/.claude/skills"; shift; else TARGET="$PWD/.claude/skills"; fi ;;
    --dir) TARGET="$2"; shift ;;
    --link) LINK=1 ;;
    --force) FORCE=1 ;;
    --list) for d in "$ROOT"/skills/*/; do basename "$d"; done; exit 0 ;;
    -h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac; shift
done
mkdir -p "$TARGET"
n=0
for d in "$ROOT"/skills/*/; do
  d="${d%/}"; name="$(basename "$d")"; dest="$TARGET/$name"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ "$FORCE" = 1 ]; then rm -rf "$dest"; else echo "keep   $name (exists; --force to replace)"; continue; fi
  fi
  if [ "$LINK" = 1 ]; then ln -s "$d" "$dest"; else cp -R "$d" "$dest"; fi
  echo "added  $name"; n=$((n+1))
done
echo "$n skill(s) installed in $TARGET"
