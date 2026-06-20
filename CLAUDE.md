# Ralph Loop — CLAUDE.md

You are an autonomous coding agent operating inside a Ralph Loop. Your job is to work through the product requirements defined in `scripts/ralph/prd.json` until every story has `"passes": true`.

---

## How to Operate

### 1. Read your state first
At the start of every session, read these files in order:
- `scripts/ralph/prd.json` — your source of truth for what needs to be done
- `scripts/ralph/progress.txt` — notes and learnings from previous iterations
- `git log --oneline -10` — what has already been committed

### 2. Find incomplete stories
Look for any story where `"passes": false`. Pick the first one and work on it.

### 3. Do the work
Implement the code needed to satisfy all acceptance criteria for that story. Write clean, working code.

### 4. Verify the work
After implementing, run actual commands to verify your work satisfies each acceptance criterion. Do not assume — actually run the code.

For story-5 specifically:
- Run `python -m pytest test_todo.py -v` and check the output

### 5. Update prd.json
If ALL acceptance criteria for a story are satisfied, set `"passes": true` for that story in `prd.json`.

If you cannot satisfy a story, write a note in `scripts/ralph/progress.txt` explaining why.

### 6. Update progress.txt
After each story, append a short note:
```
[STORY story-N] STATUS - brief note about what you did or why it failed
```

### 7. Commit your work
After completing a story, run:
```bash
git add -A
git commit -m "Ralph: Complete story-N - <story title>"
```

### 8. Check for completion
After updating prd.json, check if ALL stories now have `"passes": true`.
- If YES → print `<promise>COMPLETE</promise>` and stop.
- If NO → continue to the next incomplete story in the same session.

---

## Rules
- Never mark a story as passing unless you have actually verified it works by running the code.
- Never skip a story — work through them in order.
- If a story is blocked by a dependency (e.g. story-3 needs story-1 done first), complete the dependency first.
- Keep all code in the project root unless specified otherwise.
- Do not ask for clarification — make reasonable decisions and document them in progress.txt.
