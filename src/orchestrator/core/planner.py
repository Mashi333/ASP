from __future__ import annotations
import subprocess, re, shutil, sys
from pathlib import Path
from typing import List, Tuple
from orchestrator.types import PlanStep

def run_clingo(files: List[Path], *, timeout_s: int = 30) -> Tuple[int, str, str]:
    # Prefer clingo from PATH, but fall back to the current interpreter's module entrypoint.
    if shutil.which("clingo"):
        cmd = ["clingo"] + [str(p) for p in files]
    else:
        cmd = [sys.executable, "-m", "clingo"] + [str(p) for p in files]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
    return p.returncode, p.stdout, p.stderr

def parse_plan(stdout: str) -> List[PlanStep]:
    lines = stdout.splitlines()
    atoms_line = None
    for i, ln in enumerate(lines):
        if ln.strip().startswith("Answer:"):
            if i+1 < len(lines):
                atoms_line = lines[i+1].strip()
                break
    if not atoms_line:
        return []
    atoms = atoms_line.split()
    steps=[]
    for a in atoms:
        if a.startswith("occurs(") and a.endswith(")"):
            inner = a[len("occurs("):-1]
            m = re.match(r"(.+),(\d+)$", inner)
            if not m:
                continue
            action = m.group(1).strip()
            t = int(m.group(2))
            steps.append(PlanStep(raw=a, action=action, t=t))
    steps.sort(key=lambda s: s.t)
    return steps
