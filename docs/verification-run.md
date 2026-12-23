# Verification run (offline, self-contained)

Environment: Windows 11, Python 3.10 (venv), Node 24 / npm 11 — all dependencies from the public PyPI/npm registries; **no external services, no network calls during tests** (SQLite file is created per run, seed random fixed at 20261223).

Commands (repo root):
```
python -m venv .venv && . .venv/bin/activate   # Windows: .venv/Scripts/activate
pip install -r backend/requirements.txt
cd frontend && npm install && cd ..
python verifier/run_verifier.py
```

## Reference solution (solution/ applied to backend/ and frontend/)
```json
{
  "backend_functional": {
    "pass": true,
    "passed": "9"
  },
  "backend_performance": {
    "pass": true,
    "passed": "3"
  },
  "frontend_functional": {
    "pass": true,
    "passed": "3"
  },
  "frontend_performance": {
    "pass": true,
    "passed": "2"
  }
}
```
verdict: **PASS**

## Initial workspace (as shipped)
```json
{
  "backend_functional": {
    "pass": true,
    "passed": "9"
  },
  "backend_performance": {
    "pass": false,
    "passed": null
  },
  "frontend_functional": {
    "pass": true,
    "passed": "3"
  },
  "frontend_performance": {
    "pass": false,
    "passed": null
  }
}
```
verdict: **FAIL**

Interpretation: the initial workspace is functionally correct but fails both performance gates (backend N+1: ~4868 SQL statements per list request; frontend: 51 requests per 50-row page). The reference solution keeps every functional assertion green and passes both performance gates (2 SQL statements per request; 1 request per render/search). This demonstrates that the verifier separates "works" from "works efficiently" and that a correct reimplementation passes.
