# Lessons Learned

- Keep `aider_rotator.py` tasks scoped to 1–2 files with `--map-tokens 1024` to stay within free-tier rate/token limits.
- Always run `./scripts/gate.sh` before merging any worktree branch into `main`.
- Use 429/503 cooldowns when rotating across Groq, Gemini, and OpenRouter keys.
