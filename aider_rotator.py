#!/usr/bin/env python3
"""
Free multi-provider load-balanced Aider runner across API keys
(2x Groq, 2x Gemini, 2x OpenRouter) with persistent round-robin state.
"""
import json
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ALT_ENV = os.path.join(BASE_DIR, ".env")
STATE_FILE = os.path.join(BASE_DIR, ".rotator_state.json")

SLOTS = [
    ("groq/openai/gpt-oss-120b", "GROQ_API_KEY", "GROQ_API_KEY_1"),
    ("gemini/gemini-flash-latest", "GEMINI_API_KEY", "GEMINI_API_KEY_1"),
    ("openrouter/nvidia/nemotron-3.5-super-vl:free", "OPENROUTER_API_KEY", "OPENROUTER_API_KEY_1"),
    ("groq/openai/gpt-oss-120b", "GROQ_API_KEY", "GROQ_API_KEY_2"),
    ("openrouter/nvidia/nemotron-3.5-super-vl:free", "OPENROUTER_API_KEY", "OPENROUTER_API_KEY_2"),
]


def load_env(path: str) -> None:
    if not os.path.exists(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def get_start_index() -> int:
    try:
        with open(STATE_FILE) as f:
            return int(json.load(f).get("next_idx", 0)) % len(SLOTS)
    except Exception:
        return 0


def save_next_index(idx: int) -> None:
    try:
        with open(STATE_FILE, "w") as f:
            json.dump({"next_idx": idx % len(SLOTS)}, f)
    except Exception:
        pass


def run_aider(repo_dir: str, task: str, files: list[str] | None = None) -> int:
    load_env(ALT_ENV)
    start = get_start_index()
    for offset in range(len(SLOTS)):
        idx = (start + offset) % len(SLOTS)
        model, target_env, source_env = SLOTS[idx]
        key = os.environ.get(source_env) or os.environ.get(target_env)
        if not key:
            continue
        env = os.environ.copy()
        env[target_env] = key
        cmd = [
            "aider",
            "--model", model,
            "--map-tokens", "1024",
            "--yes",
            "--no-auto-commits",
            "--test-cmd", "./scripts/gate.sh",
            "--message", task,
        ] + (files or [])
        print(f"\n>>> Slot {idx + 1}/{len(SLOTS)}: {model} ({source_env})")
        try:
            res = subprocess.run(cmd, cwd=repo_dir, env=env, timeout=300)
            if res.returncode == 0:
                save_next_index(idx + 1)
                return 0
            print(f"[WARN] Slot {idx + 1} exited {res.returncode}, rotating to next key...")
        except subprocess.TimeoutExpired:
            print(f"[WARN] Slot {idx + 1} timed out after 300s, rotating to next key...")
    return 1


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: aider_rotator.py <repo_dir> <task> [file1 file2 ...]")
        sys.exit(2)
    sys.exit(run_aider(sys.argv[1], sys.argv[2], sys.argv[3:]))
