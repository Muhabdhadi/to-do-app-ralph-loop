# Ralph Loop Example

A complete, working Ralph Loop setup that autonomously builds a Python Todo CLI app using Claude Code.

## What This Does

The Ralph Loop runs Claude Code in a continuous loop, feeding it your `prd.json` requirements. Each iteration:
1. Reads what stories are still incomplete
2. Implements the code to satisfy them
3. Verifies the work actually runs
4. Updates `prd.json` (marks stories as passing)
5. Commits to git
6. Repeats until everything is done

## Prerequisites

```bash
# 1. Install Claude Code
npm install -g @anthropic-ai/claude-code

# 2. Authenticate Claude Code
claude login

# 3. Install jq (for JSON parsing in the loop)
brew install jq          # macOS
sudo apt install jq      # Ubuntu/Debian
```

## Project Structure

```
ralph-example/
├── CLAUDE.md                    ← Instructions fed to Claude every iteration
├── README.md                    ← This file
└── scripts/
    └── ralph/
        ├── ralph.sh             ← The loop runner (run this!)
        ├── prd.json             ← Your requirements (stories + pass/fail status)
        └── progress.txt         ← Running log of what's been done
```

After Ralph runs, Claude will also create:
```
├── todo.py                      ← The app it builds
├── test_todo.py                 ← Tests it writes
└── todos.json                   ← App's data file (created at runtime)
```

## How to Run

```bash
cd ralph-example

# Initialise git (required — Ralph uses git as memory)
git init
git add -A
git commit -m "Initial commit"

# Start the loop!
./scripts/ralph/ralph.sh
```

## How to Customise for Your Own Project

### 1. Edit `scripts/ralph/prd.json`
Replace the user stories with your own:
```json
{
  "project": "My App",
  "goal": "What you want to build",
  "userStories": [
    {
      "id": "story-1",
      "title": "Feature name",
      "description": "What the user can do",
      "acceptanceCriteria": [
        "Specific, testable condition 1",
        "Specific, testable condition 2"
      ],
      "passes": false
    }
  ]
}
```

**Key tip:** Make acceptance criteria *specific and runnable*. Instead of:
> ❌ "The app works correctly"

Write:
> ✅ "Running `python app.py --help` exits with code 0 and prints usage"

### 2. Edit `CLAUDE.md`
Customise the instructions for your stack:
- Change verification commands (e.g. `npm test` instead of `pytest`)
- Add project-specific rules (coding style, file structure)
- Specify tech stack constraints

### 3. Tune `ralph.sh`
- `MAX_ITERATIONS=20` — increase for complex projects
- `sleep 3` — adjust the pause between iterations

## How the Loop Stops

Ralph exits when **either**:
- All stories in `prd.json` have `"passes": true`
- Claude prints `<promise>COMPLETE</promise>` **and** prd.json confirms it
- `MAX_ITERATIONS` is reached (safety cap)

## Monitoring Progress

While Ralph is running, you can check progress in another terminal:

```bash
# See which stories are done
cat scripts/ralph/prd.json | jq '.userStories[] | {id, title, passes}'

# Read the running log
cat scripts/ralph/progress.txt

# See what Claude has committed
git log --oneline
```

## Tips for Success

1. **Good acceptance criteria = fast loops.** The more specific and runnable, the better Claude can verify its own work.
2. **Always include a "tests pass" story.** Forces Claude to write and run real tests.
3. **Use git.** The commit history is Ralph's long-term memory across context windows.
4. **Start small.** 5–10 stories is a good first run. You can always add more.
5. **Watch the first iteration.** If Claude is going in the wrong direction, stop and fix your CLAUDE.md instructions.
