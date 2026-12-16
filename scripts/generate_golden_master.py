"""Capture the established API on 50 repeatable inputs, excluding only the clock."""
import io
import json
import random
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import mock_open, patch

from app import report_generator as module


def observed(items, sales_type):
    """Include return value, console, and log format; ignore nondeterministic dates."""
    generator = getattr(module, "generate_report", None) or getattr(module, "proc")
    with patch("builtins.open", mock_open()) as log, redirect_stdout(io.StringIO()) as console:
        result = generator(items, sales_type)
    result.pop("date")
    record = log().write.call_args.args[0]
    return {"report": result, "stdout": console.getvalue(), "log_tail": record.split(" - ", 1)[1]}


def main():
    rng = random.Random(217)
    fixtures = []
    for case in range(50):
        items = [
            {"name": f"case{case}-item{i}", "price": rng.choice([0, 1000, 1001, rng.randint(1, 6000)]), "qty": rng.randint(-1, 9)}
            for i in range(rng.randint(0, 8))
        ]
        sales_type = ("retail", "wholesale", "other")[case % 3]
        fixtures.append({"items": items, "sales_type": sales_type, "expected": observed(items, sales_type)})
    target = Path(__file__).resolve().parents[1] / "tests/golden_master.json"
    target.write_text(json.dumps(fixtures, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Captured {len(fixtures)} cases from {module.__file__} to {target.name}")


if __name__ == "__main__":
    main()
