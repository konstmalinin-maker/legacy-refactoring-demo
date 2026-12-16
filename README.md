# Legacy report refactoring

Educational report generator from practical assignment 17. Branch `main` is the frozen legacy baseline plus its characterization suite; `feature/refactor-report-generator` contains the stepwise refactoring and extensions. The old source, default public behaviour, and quirk that count includes the bonus line are available in history.

```bash
python -m pip install -r requirements.txt
python -m pytest -v
python -m pytest --cov=app --cov-report=term-missing --cov-fail-under=90
```

Golden snapshots contain 50 deterministic fixtures including the logged total and printed output. The timestamp is checked separately with a fixed clock; regenerate only when reviewing an intentional contract change. A real SMTP transport is optional and is never used by default. Local tests verify it without delivering an external email.
