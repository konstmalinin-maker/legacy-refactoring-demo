import datetime

DISCOUNT_RATE = 0.1
TAX_RATE = 0.2
LOG_FILE = "report.log"
PRICE_THRESHOLD = 1000
WHOLESALE_FACTOR = 0.95
BIG_ORDER_THRESHOLD = 10000
BONUS_RATE = 0.05


def _apply_item_discount(price: float) -> float:
    return price * (1 - DISCOUNT_RATE) if price > PRICE_THRESHOLD else price


def _apply_sales_type_price(price: float, sales_type: str) -> float:
    if sales_type == "retail":
        return price * (1 + TAX_RATE)
    if sales_type == "wholesale":
        return price * WHOLESALE_FACTOR
    return price


def _calculate_line_total(price: float, quantity: int) -> float:
    return price * quantity


def _apply_big_order_bonus(total: float) -> tuple[float, str | None]:
    if total > BIG_ORDER_THRESHOLD:
        bonus = total * BONUS_RATE
        return total - bonus, f"Bonus: -{bonus:.2f}"
    return total, None


def _build_report(items: list[dict], sales_type: str) -> tuple[list[str], float]:
    lines = []
    total = 0
    for item in items:
        if item["qty"] <= 0:
            continue
        price = _apply_item_discount(item["price"])
        price = _apply_sales_type_price(price, sales_type)
        line_total = _calculate_line_total(price, item["qty"])
        total += line_total
        lines.append(f"{item['name']}: {line_total:.2f}")
    total, bonus_line = _apply_big_order_bonus(total)
    if bonus_line is not None:
        lines.append(bonus_line)
    return lines, total


def _log_report(total: float) -> None:
    with open(LOG_FILE, "a") as handle:
        handle.write(f"{datetime.datetime.now()} - Total: {total}\n")


def _print_summary(total: float, lines: list[str]) -> None:
    print(f"Report generated. Total: {total}")
    print(f"Items processed: {len(lines)}")


def generate_report(items: list[dict], sales_type: str) -> dict:
    """Calculate a report, log its total, and print its short summary."""
    lines, total = _build_report(items, sales_type)
    _log_report(total)
    _print_summary(total, lines)
    return {
        "lines": lines,
        "total": total,
        "count": len(lines),
        "date": str(datetime.datetime.now()),
    }


def generate_report_v2(items: list[dict], sales_type: str) -> dict:
    """Legacy duplicate retained briefly to check parity after extraction."""
    return generate_report(items, sales_type)
