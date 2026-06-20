#!/usr/bin/env bash
# =============================================================================
# ralph.sh — The Ralph Loop
# Runs Claude Code in a loop until all PRD stories are complete.
# Usage: ./scripts/ralph/ralph.sh
# =============================================================================

set -euo pipefail

# ── Config ────────────────────────────────────────────────────────────────────
PRD="scripts/ralph/prd.json"
PROGRESS="scripts/ralph/progress.txt"
MAX_ITERATIONS=20         # Safety cap — prevents infinite loops
ITERATION=0

# ── Colors ───────────────────────────────────────────────────────────────────
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# ── Helpers ──────────────────────────────────────────────────────────────────
log()  { echo -e "${CYAN}[Ralph]${NC} $*"; }
ok()   { echo -e "${GREEN}[Ralph]${NC} $*"; }
warn() { echo -e "${YELLOW}[Ralph]${NC} $*"; }
err()  { echo -e "${RED}[Ralph]${NC} $*"; }

check_deps() {
  if ! command -v claude &>/dev/null; then
    err "Claude Code not found. Install with: npm install -g @anthropic-ai/claude-code"
    exit 1
  fi
  if ! command -v jq &>/dev/null; then
    err "jq not found. Install with: brew install jq (macOS) or apt install jq (Linux)"
    exit 1
  fi
}

all_stories_passing() {
  # Returns 0 (true) if every story has "passes": true
  local failing
  failing=$(jq '[.userStories[] | select(.passes == false)] | length' "$PRD")
  [ "$failing" -eq 0 ]
}

count_passing() {
  jq '[.userStories[] | select(.passes == true)] | length' "$PRD"
}

count_total() {
  jq '.userStories | length' "$PRD"
}

print_status() {
  local passing total
  passing=$(count_passing)
  total=$(count_total)
  log "Progress: ${passing}/${total} stories complete"
  jq -r '.userStories[] | "  [\(.passes | if . then "✓" else " " end)] \(.id): \(.title)"' "$PRD"
}

# ── Pre-flight ────────────────────────────────────────────────────────────────
check_deps

# Ensure git repo exists
if [ ! -d ".git" ]; then
  warn "No git repo found. Initialising..."
  git init
  git add -A
  git commit -m "Ralph: Initial commit" --allow-empty
fi

log "Starting Ralph Loop 🔄"
log "Project: $(jq -r '.project' "$PRD")"
log "Goal: $(jq -r '.goal' "$PRD")"
echo ""
print_status
echo ""

# ── Main Loop ─────────────────────────────────────────────────────────────────
while true; do
  ITERATION=$((ITERATION + 1))

  # Safety cap
  if [ "$ITERATION" -gt "$MAX_ITERATIONS" ]; then
    err "Reached maximum iterations ($MAX_ITERATIONS). Stopping."
    err "Check progress.txt and prd.json to see what's stuck."
    exit 1
  fi

  # Check if already done
  if all_stories_passing; then
    echo ""
    ok "════════════════════════════════════════"
    ok "  ALL STORIES COMPLETE — Ralph is done! "
    ok "════════════════════════════════════════"
    print_status
    exit 0
  fi

  log "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  log "Iteration $ITERATION / $MAX_ITERATIONS"
  log "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

  # Run Claude Code — feeds CLAUDE.md as context, runs in full auto
  # --dangerously-skip-permissions allows it to run without prompting
  OUTPUT=$(claude \
    --dangerously-skip-permissions \
    --print \
    "Read CLAUDE.md for your instructions. Then read scripts/ralph/prd.json and scripts/ralph/progress.txt. Work through the next incomplete story." \
    2>&1) || true

  echo "$OUTPUT"

  # Check if Claude declared completion
  if echo "$OUTPUT" | grep -q "<promise>COMPLETE</promise>"; then
    echo ""
    ok "Claude declared COMPLETE. Verifying prd.json..."
    if all_stories_passing; then
      ok "════════════════════════════════════════"
      ok "  ALL STORIES VERIFIED — Ralph is done! "
      ok "════════════════════════════════════════"
      print_status
      exit 0
    else
      warn "Claude said COMPLETE but prd.json still has failing stories. Continuing..."
    fi
  fi

  # Brief pause between iterations
  echo ""
  print_status
  echo ""
  log "Waiting 3 seconds before next iteration..."
  sleep 3
done
