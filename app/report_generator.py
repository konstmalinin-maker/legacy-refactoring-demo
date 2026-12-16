import datetime

DISCOUNT_RATE = 0.1
TAX_RATE = 0.2
LOG_FILE = "report.log"


def proc(data, typ):
    """Calculates, writes, prints, and returns a report."""
    res = []
    total = 0
    for item in data:
        if item['qty'] <= 0:
            continue
        price = item['price']
        if price > 1000:
            price = price * (1 - DISCOUNT_RATE)
        if typ == 'retail':
            price = price * (1 + TAX_RATE)
        elif typ == 'wholesale':
            price = price * 0.95
        line_total = price * item['qty']
        total += line_total
        res.append(f"{item['name']}: {line_total:.2f}")

    if total > 10000:
        bonus = total * 0.05
        total -= bonus
        res.append(f"Bonus: -{bonus:.2f}")

    with open(LOG_FILE, 'a') as f:
        f.write(f"{datetime.datetime.now()} - Total: {total}\n")

    print(f"Report generated. Total: {total}")
    print(f"Items processed: {len(res)}")
    return {
        'lines': res,
        'total': total,
        'count': len(res),
        'date': str(datetime.datetime.now()),
    }


def proc_v2(data, typ):
    """Second copy of the same legacy calculation and effects."""
    res = []
    total = 0
    for item in data:
        if item['qty'] <= 0:
            continue
        price = item['price']
        if price > 1000:
            price = price * (1 - DISCOUNT_RATE)
        if typ == 'retail':
            price = price * (1 + TAX_RATE)
        elif typ == 'wholesale':
            price = price * 0.95
        line_total = price * item['qty']
        total += line_total
        res.append(f"{item['name']}: {line_total:.2f}")

    if total > 10000:
        bonus = total * 0.05
        total -= bonus
        res.append(f"Bonus: -{bonus:.2f}")

    with open(LOG_FILE, 'a') as f:
        f.write(f"{datetime.datetime.now()} - Total: {total}\n")

    print(f"Report generated. Total: {total}")
    print(f"Items processed: {len(res)}")
    return {
        'lines': res,
        'total': total,
        'count': len(res),
        'date': str(datetime.datetime.now()),
    }
