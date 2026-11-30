#!/bin/bash
# Install the video editor from this skill's toolkit into a work folder.
# usage: bash install-editor.sh <target-dir>
# Refuses to overwrite an existing editor; use --update to refresh scripts, styles and assets while
# keeping the creator's brand.md, music/ and projects/.
set -euo pipefail
SKILL="$(cd "$(dirname "$0")" && pwd)"
TARGET="${1:?usage: install-editor.sh <target-dir> [--update]}"
MODE="${2:-}"
if [ -e "$TARGET/scripts/reel_cut.py" ] && [ "$MODE" != "--update" ]; then
  echo "an editor already exists at $TARGET; not overwriting (add --update to refresh it)" >&2
  exit 1
fi
mkdir -p "$TARGET/projects" "$TARGET/music"
for d in scripts styles assets; do rm -rf "$TARGET/$d"; cp -R "$SKILL/toolkit/$d" "$TARGET/$d"; done
[ -e "$TARGET/brand.md" ] || cp "$SKILL/toolkit/brand.md" "$TARGET/brand.md"
echo "editor installed at $TARGET"
echo "next: check the tools in $SKILL/references/setup.md"
