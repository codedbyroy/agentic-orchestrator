# Agentic Orchestrator

A lightweight, crash-safe multi-agent orchestration toolkit for shipping software faster using isolated git worktrees, multi-provider API key rotation, local LLM planning, and timed UX verification loops.

## Workflows

### 1. Manager / Worker / Reviewer Split
- **Manager** scopes tasks into small, independent 1–2 file slices and tracks progress in `memory/projects.md`.
- **Workers** execute in isolated git worktrees (`.worktrees/oc-1..4`) so parallel edits never collide on `main`.
- **Reviewer / Gate** inspects diffs and runs `./scripts/gate.sh` (unit tests, typecheck, and production build) before any branch merges into `main`.

### 2. Multi-Provider Key Rotation (`aider_rotator.py`)
Load-balances `aider` across free-tier providers (**Groq -> Gemini -> OpenRouter**) with automatic `429`/`503` cooldown tracking in `.rotator_state.json` and `--map-tokens 1024` to stay within free-tier context limits on 1–2 file tasks.

```bash
python3 aider_rotator.py /path/to/repo "Add unit tests for dateUtils" src/dateUtils.ts src/dateUtils.test.ts
```

### 3. Parallel Worktree Swarm (`opencode_swarm.py`)
Spawns up to 4 parallel workers in isolated git worktrees (`.worktrees/oc-1` through `.worktrees/oc-4` on branches `feat/oc-1..4`), then lets you review, run `./scripts/gate.sh`, and merge cleanly.

```bash
python3 opencode_swarm.py /path/to/repo \
  "Task 1: Fix filter edge case" \
  "Task 2: Complete Hindi card labels" \
  "Task 3: Add inline scope indicator" \
  "Task 4: Add regression tests"
```

### 4. Local Model + RAG Planning (`alt_local_runner.py`)
Runs a local Ollama model (`qwen2.5-coder:3b`) grounded with `memory/playbook.md`, `memory/lessons.md`, and `memory/projects.md` for offline/zero-cost planning and JSONL training-data collection.

```bash
python3 alt_local_runner.py "Plan the next 2-file refactor for my-repo"
```

### 5. Timed User Mission QA Loop
Run progressive timed UX missions (**15s -> 10s -> 5s**) across diverse user personas (first-time mobile user, keyboard-only user, non-English user) to catch friction early and feed fixes directly back into the worker queue.

## Prerequisites
- Python 3.10+
- Git 2.30+ (with `git worktree` support)
- [Aider](https://aider.chat/) (`pip install aider-chat`) for `aider_rotator.py`
- [OpenCode](https://opencode.ai/) CLI for `opencode_swarm.py`
- [Ollama](https://ollama.com/) (`ollama pull qwen2.5-coder:3b`) for `alt_local_runner.py`

## Quickstart & Configuration

1. Clone the repository:
   ```bash
   git clone https://github.com/codedbyroy/agentic-orchestrator.git
   cd agentic-orchestrator
   ```
2. Copy `.env.example` to `.env` and add your API keys:
   ```bash
   cp .env.example .env
   ```
   > **Note:** `.env` and `.rotator_state.json` are gitignored—never commit real API keys.
3. Customize `memory/playbook.md`, `memory/lessons.md`, and `memory/projects.md` for your repositories.
