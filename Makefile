PY ?= .venv/Scripts/python
ifeq ($(OS),)
PY := .venv/bin/python
endif

setup:
	python -m venv .venv
	$(PY) -m pip install -r backend/requirements.txt
	cd frontend && npm install

api:
	$(PY) -m uvicorn app.main:app --app-dir backend --port 8000 --reload

web:
	cd frontend && npm run dev

test:
	$(PY) -m pytest -q backend/tests verifier/test_perf_backend.py

verify:
	$(PY) verifier/run_verifier.py

.PHONY: setup api web test verify
