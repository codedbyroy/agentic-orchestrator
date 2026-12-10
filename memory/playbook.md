# Orchestration Playbook

1. **Scope & Plan**: Break work into small, independent 1–2 file tasks.
2. **Isolated Execution**: Run workers in separate git worktrees (`.worktrees/oc-1..4`) so parallel edits never collide.
3. **Review Gate**: Inspect diffs and run `./scripts/gate.sh` (tests + typecheck + build) before merging to `main`.
4. **Log Outcomes**: Record wins, errors, and lessons in `memory/lessons.md` and `memory/projects.md`.
