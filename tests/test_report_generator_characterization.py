"""Public output and observable effects of the unmodified legacy implementation."""
import datetime
from unittest.mock import patch, mock_open, call

import pytest

from app import report_generator as module
from app.report_generator import generate_report

SAMPLE = [
    dict(name="Widget A", price=500, qty=2),
    dict(name="Widget B", price=1500, qty=1),
    dict(name="Widget C", price=100, qty=0),
    dict(name="Widget D", price=200, qty=3),
]
FIXED = datetime.datetime(2026, 12, 16, 11, 0, 0)


@pytest.fixture(autouse=True)
def isolate_effects():
    """Intercept logging, stdout and calendar without altering calculations."""
    handle = mock_open()
    with patch("builtins.open", handle), patch("builtins.print") as printer:
        with patch("app.report_generator.datetime") as calendar:
            calendar.datetime.now.return_value = FIXED
            yield handle, printer


def test_retail_lines():
    """Retail tax follows the price discount; order of lines and omission of zero preserved."""
    assert generate_report(SAMPLE, "retail") == {
        "lines": ["Widget A: 1200.00", "Widget B: 1620.00", "Widget D: 720.00"],
        "total": pytest.approx(3540.0), "count": 3, "date": str(FIXED),
    }


def test_wholesale_total():
    """Wholesale factor applies after the per-item reduction."""
    assert generate_report(SAMPLE, "wholesale")["total"] == pytest.approx(2802.5)


def test_bonus_count_legacy_quirk():
    """The count includes the bonus line even though it is not an item."""
    result = generate_report([dict(name="Expensive", price=5000, qty=3)], "retail")
    assert result["total"] == pytest.approx(15390)
    assert result["lines"] == ["Expensive: 16200.00", "Bonus: -810.00"]
    assert result["count"] == 2


def test_append_log(isolate_effects):
    """Append mode, one record, exact clock stamp and total."""
    handle, _ = isolate_effects
    generate_report([], "retail")
    handle.assert_called_once_with("report.log", "a")
    handle().write.assert_called_once_with(f"{FIXED} - Total: 0\n")


def test_print_summary(isolate_effects):
    """Preserve both stdout messages, their order and formatting."""
    _, printer = isolate_effects
    generate_report([], "retail")
    assert printer.call_args_list == [
        call("Report generated. Total: 0"), call("Items processed: 0")
    ]


def test_empty_report():
    """Initial zero remains an int, as reflected in the legacy report and its output."""
    result = generate_report([], "retail")
    assert result == {"lines": [], "total": 0, "count": 0, "date": str(FIXED)}
    assert type(result["total"]) is int


def test_nonpositive_quantities():
    """Both zero and negative item quantities are skipped."""
    result = generate_report([dict(name="X", price=200, qty=0), dict(name="Y", price=300, qty=-2)], "retail")
    assert result["lines"] == []
    assert result["total"] == 0


def test_no_duplicate_entry_point():
    """The obsolete public function disappears intentionally; golden behavior remains."""
    assert not hasattr(module, "generate_report_v2")
    assert not hasattr(module, "proc_v2")


def test_unknown_type_uses_base_price():
    """Unknown types are accepted and receive neither VAT nor wholesale factor."""
    assert generate_report([dict(name="X", price=100, qty=1)], "unknown")["lines"] == ["X: 100.00"]


@pytest.mark.parametrize("price,expected", [(1000, 1000.0), (1001, 900.9)])
def test_discount_strict_threshold(price, expected):
    """At the exact threshold there is no reduction; immediately above, there is."""
    assert generate_report([dict(name="X", price=price, qty=1)], "unknown")["total"] == pytest.approx(expected)


def test_bonus_strict_threshold():
    """A total equal to 10000 does not qualify."""
    result = generate_report([dict(name="X", price=1000, qty=10)], "other")
    assert result["lines"] == ["X: 10000.00"]
    assert result["total"] == 10000


def test_custom_writer_and_printer(isolate_effects):
    """Inject side-effect collectors and verify the default file and print are untouched."""
    handle, printer = isolate_effects
    log_calls, output = [], []
    result = generate_report(SAMPLE, "retail", log_writer=log_calls.append, printer=output.append)
    assert log_calls == [result["total"]]
    assert output == ["Report generated. Total: 3540.0", "Items processed: 3"]
    handle.assert_not_called()
    printer.assert_not_called()


def test_export_sprout_method():
    """New explicit contract: 7% duty, no retail VAT, usual price discount."""
    result = generate_report([dict(name="X", price=1500, qty=1)], "export")
    assert result["total"] == pytest.approx(1444.5)
    assert result["lines"] == ["X: 1444.50"]
