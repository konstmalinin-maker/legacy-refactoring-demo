import datetime
import smtplib
from email.message import EmailMessage
from collections.abc import Callable

DISCOUNT_RATE = 0.1
TAX_RATE = 0.2
LOG_FILE = "report.log"
PRICE_THRESHOLD = 1000
WHOLESALE_FACTOR = 0.95
BIG_ORDER_THRESHOLD = 10000
BONUS_RATE = 0.05
EXPORT_DUTY_RATE = 0.07


def _apply_item_discount(price: float) -> float:
    return price * (1 - DISCOUNT_RATE) if price > PRICE_THRESHOLD else price


def _apply_sales_type_price(price: float, sales_type: str) -> float:
    if sales_type == "retail":
        return price * (1 + TAX_RATE)
    if sales_type == "wholesale":
        return price * WHOLESALE_FACTOR
    return price


def _apply_export_price(price: float) -> float:
    """Apply the export duty without applying retail VAT."""
    return price * (1 + EXPORT_DUTY_RATE)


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
        price = _apply_export_price(price) if sales_type == "export" else _apply_sales_type_price(price, sales_type)
        line_total = _calculate_line_total(price, item["qty"])
        total += line_total
        lines.append(f"{item['name']}: {line_total:.2f}")
    total, bonus_line = _apply_big_order_bonus(total)
    if bonus_line is not None:
        lines.append(bonus_line)
    return lines, total


def _default_file_log_writer(total: float) -> None:
    with open(LOG_FILE, "a") as handle:
        handle.write(f"{datetime.datetime.now()} - Total: {total}\n")


def _print_summary(total: float, lines: list[str], printer: Callable[[str], None]) -> None:
    printer(f"Report generated. Total: {total}")
    printer(f"Items processed: {len(lines)}")


def generate_report(
    items: list[dict],
    sales_type: str,
    *,
    log_writer: Callable[[float], None] | None = None,
    printer: Callable[[str], None] | None = None,
    smtp_settings: dict | None = None,
) -> dict:
    """Calculate a report, log its total, and print its short summary."""
    lines, total = _build_report(items, sales_type)
    writer = _default_file_log_writer if log_writer is None else log_writer
    writer(total)
    _print_summary(total, lines, print if printer is None else printer)
    report = {
        "lines": lines,
        "total": total,
        "count": len(lines),
        "date": str(datetime.datetime.now()),
    }
    if smtp_settings is not None:
        message = EmailMessage()
        message["From"] = smtp_settings["sender"]
        message["To"] = smtp_settings["recipient"]
        message["Subject"] = "Sales report"
        message.set_content("\n".join(report["lines"]) + f"\nTotal: {total}")
        with smtplib.SMTP(smtp_settings["host"], smtp_settings["port"], timeout=5) as session:
            session.send_message(message)
    return report
