#!/usr/bin/env python3
"""
4-worker parallel OpenCode runner using 4 free models (no API keys needed).
Each worker runs in its own isolated git worktree under <repo_dir>/.worktrees/oc-<i>.
Usage:
  opencode_swarm.py <repo_dir> "<task1>" ["<task2>" "<task3>" "<task4>"]
"""
import concurrent.futures
import os
import subprocess
import sys
import time

MODELS = [
    "opencode/deepseek-v4.1-flash-free",
    "opencode/nemotron-3.5-super-vl-free",
    "opencode/mimo-v2.6-flash-free",
    "opencode/flint-40b-free",
]


def ensure_worktree(repo_dir: str, idx: int) -> str:
    wt_dir = os.path.join(repo_dir, ".worktrees", f"oc-{idx}")
    branch = f"feat/oc-{idx}"
    if not os.path.exists(wt_dir):
        subprocess.run(
            ["git", "worktree", "add", "-B", branch, wt_dir, "HEAD"],
            cwd=repo_dir,
            check=True,
            capture_output=True,
        )
    return wt_dir


def run_worker(repo_dir: str, idx: int, model: str, task: str) -> str:
    t0 = time.time()
    wt_dir = ensure_worktree(repo_dir, idx)
    try:
        res = subprocess.run(
            ["opencode", "run", "-m", model, task],
            cwd=wt_dir,
            capture_output=True,
            text=True,
            timeout=300,
        )
        dt = round(time.time() - t0, 1)
        tail = (res.stdout or res.stderr).strip().splitlines()[-1:] or [""]
        return f"[oc-{idx} | {model} | rc={res.returncode} | {dt}s | {wt_dir}] {tail[0][:120]}"
    except Exception as e:
        return f"[oc-{idx} | {model} | ERR | {round(time.time()-t0,1)}s] {e}"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print('Usage: opencode_swarm.py <repo_dir> "<task1>" ["<task2>" ...]')
        sys.exit(2)
    repo = os.path.abspath(sys.argv[1])
    tasks = sys.argv[2:6]
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(tasks)) as ex:
        futs = [
            ex.submit(run_worker, repo, i + 1, MODELS[i % len(MODELS)], t)
            for i, t in enumerate(tasks)
        ]
        for fut in concurrent.futures.as_completed(futs):
            print(fut.result())
