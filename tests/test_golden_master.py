"""Golden Master pins a wider range of outputs than hand-picked examples."""
import json
from pathlib import Path

from scripts.generate_golden_master import observed


def test_golden_master():
    cases = json.loads(Path(__file__).with_name("golden_master.json").read_text(encoding="utf-8"))
    assert len(cases) == 50
    for number, case in enumerate(cases, 1):
        assert observed(case["items"], case["sales_type"]) == case["expected"], f"golden case {number}"
