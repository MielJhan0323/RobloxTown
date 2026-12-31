#!/bin/bash
# Pull the latest scripts + recording guide onto the laptop (no git needed).
# Usage (in Terminal):  bash ~/RobloxTown/tools/laptop/sync.sh
set -e
BASE="https://raw.githubusercontent.com/MielJhan0323/RobloxTown/claude/clever-maxwell-t5glbr"
DIR="$HOME/RobloxTown"
mkdir -p "$DIR/scripts" "$DIR/tools/laptop/games/naughty-list-elves" "$DIR/raw"
# A file that isn't on GitHub (e.g. a music-only story with no script) is skipped, not fatal.
get() { if curl -fsSL "$BASE/$1" -o "$DIR/$1.tmp" 2>/dev/null; then mv "$DIR/$1.tmp" "$DIR/$1"; echo "  got $1"; else rm -f "$DIR/$1.tmp"; echo "  skip $1 (not on GitHub)"; fi; }
echo "Syncing from GitHub..."
get CLAUDE.md
get tools/laptop/RECORDING.md
get tools/laptop/sync.sh
get tools/laptop/StoryKit.lua
get tools/laptop/GAME_DEV.md
get tools/laptop/games/naughty-list-elves/GAME_DESIGN.md
get scripts/INDEX.md
get scripts/STYLE_GUIDE.md
get scripts/CAST.md
get scripts/_TEMPLATE.md
for slug in $(grep -E '^\| [a-z0-9-]+ \|' "$DIR/scripts/INDEX.md" | awk -F'|' '{gsub(/ /,"",$2); print $2}'); do
  get "scripts/$slug.md"
  curl -fsSL "$BASE/scripts/$slug.setup.md" -o "$DIR/scripts/$slug.setup.md" 2>/dev/null && echo "  got scripts/$slug.setup.md" || rm -f "$DIR/scripts/$slug.setup.md"
  mkdir -p "$DIR/tools/laptop/prompts"
  curl -fsSL "$BASE/tools/laptop/prompts/$slug.md" -o "$DIR/tools/laptop/prompts/$slug.md" 2>/dev/null && echo "  got tools/laptop/prompts/$slug.md" || rm -f "$DIR/tools/laptop/prompts/$slug.md"
  true
  mkdir -p "$DIR/raw/$slug"
done
echo "Done. Stories:"; grep -E '^\| [a-z0-9-]+ \|' "$DIR/scripts/INDEX.md"
