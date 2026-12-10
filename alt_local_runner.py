#!/usr/bin/env python3
"""Crash-safe local orchestrator using Ollama + memory RAG + gate checks."""

import json
import os
import subprocess
import sys
import urllib.request

ALT_MEM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL = os.environ.get("ALT_LOCAL_MODEL", "qwen2.5-coder:3b")


def read_memory(name: str) -> str:
    path = os.path.join(ALT_MEM, name)
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def ask_ollama(prompt: str, timeout: int = 120) -> str:
    system_ctx = (
        "You are Alt, a strict local orchestrator. Output ONLY exact shell commands "
        "using isolated git worktrees and ./scripts/gate.sh.\n\n"
        "=== PLAYBOOK ===\n" + read_memory("playbook.md") + "\n\n"
        "=== LESSONS ===\n" + read_memory("lessons.md")
    )
    payload = json.dumps({
        "model": MODEL,
        "prompt": f"{system_ctx}\n\nTask: {prompt}\nCommand:",
        "stream": False,
        "options": {"num_ctx": 4096, "temperature": 0.1},
    }).encode("utf-8")
    req = urllib.request.Request(OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8")).get("response", "").strip()


def run_cmd(cmd: str, timeout: int = 600) -> int:
    print(f"\n>>> {cmd}")
    try:
        res = subprocess.run(cmd, shell=True, timeout=timeout)
        return res.returncode
    except subprocess.TimeoutExpired:
        print(f"[TIMEOUT] Command exceeded {timeout}s.")
        return 124


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 alt_local_runner.py \"<task description>\"")
        sys.exit(1)
    task = " ".join(sys.argv[1:])
    cmd = ask_ollama(task)
    print("\nSuggested command:\n", cmd)
    if input("\nRun this command? [y/N]: ").strip().lower() == "y":
        rc = run_cmd(cmd, timeout=600)
        print(f"Exited with code {rc}")
