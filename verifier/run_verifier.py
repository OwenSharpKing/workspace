"""One-shot verifier for the order-dashboard performance task.

Usage (repo root):
    python verifier/run_verifier.py [--workspace .]

Runs, in order:
  1. backend functional tests        (backend/tests)
  2. backend performance gates       (verifier/test_perf_backend.py)
  3. frontend functional tests       (frontend/tests/app.test.jsx)
  4. frontend performance gates      (verifier/frontend_perf.test.jsx)

Prints a JSON summary and exits 0 only when every gate passes.

The verifier never reads the solution/ directory and does not assume any
particular implementation; it only measures the observable contract and cost.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd, cwd, env=None):
    proc = subprocess.run(
        cmd, cwd=str(cwd), env=env, capture_output=True, text=True, shell=False
    )
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def try_venv_python(root: Path) -> str:
    candidates = [
        root / ".venv" / "Scripts" / "python.exe",
        root / ".venv" / "bin" / "python",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return sys.executable


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", default=str(ROOT))
    a = ap.parse_args()
    ws = Path(a.workspace).resolve()
    py = try_venv_python(ws)

    env = dict(os.environ)
    env.setdefault("PYTHONUNBUFFERED", "1")

    report = {"workspace": str(ws), "gates": {}}

    # 1) backend functional
    code, out = run(
        [py, "-m", "pytest", "-q", "backend/tests", "-p", "no:cacheprovider"],
        ws, env,
    )
    report["gates"]["backend_functional"] = {"pass": code == 0, "tail": out[-800:]}

    # 2) backend perf gates
    code2, out2 = run(
        [py, "-m", "pytest", "-q", "verifier/test_perf_backend.py", "-p", "no:cacheprovider"],
        ws, env,
    )
    report["gates"]["backend_performance"] = {"pass": code2 == 0, "tail": out2[-800:]}

    # 3) frontend (functional + perf in one run; perf test copied in temporarily)
    fe = ws / "frontend"
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    perf_src = ws / "verifier" / "frontend_perf.test.jsx"
    perf_dst = fe / "tests" / "_verifier_perf.test.jsx"
    fe_ok = fe.exists() and npm is not None
    if fe_ok and not (fe / "node_modules").exists():
        run([npm, "install", "--no-audit", "--no-fund", "--silent"], fe, env)
    if fe_ok and perf_src.exists():
        shutil.copy(perf_src, perf_dst)
        try:
            # functional only
            code3, out3 = run([npm, "exec", "--", "vitest", "run", "tests/app.test.jsx"], fe, env)
            # perf only
            code4, out4 = run(
                [npm, "exec", "--", "vitest", "run", "tests/_verifier_perf.test.jsx"], fe, env
            )
        finally:
            if perf_dst.exists():
                perf_dst.unlink()
        report["gates"]["frontend_functional"] = {"pass": code3 == 0, "tail": out3[-800:]}
        report["gates"]["frontend_performance"] = {"pass": code4 == 0, "tail": out4[-800:]}
    else:
        report["gates"]["frontend_functional"] = {"pass": False, "tail": "frontend or npm missing"}
        report["gates"]["frontend_performance"] = {"pass": False, "tail": "frontend or npm missing"}

    verdict = all(g["pass"] for g in report["gates"].values())
    report["verdict"] = "PASS" if verdict else "FAIL"
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if verdict else 1


if __name__ == "__main__":
    raise SystemExit(main())
