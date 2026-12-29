from datetime import date
from models import Item, Receipt
from read_receipt import read_receipt, is_too_small
from database import save_receipt
from products import update_products

BLANK = ["", "", None, [], None, None, None, False]

def to_dollars(cents):
    return None if cents is None else cents / 100

def to_cents(dollars):
    return None if dollars is None else round(float(dollars) * 100)

def read_photo(photo):
    if photo is None:
        return ["Please choose a photo first"] + BLANK
    if is_too_small(photo):
        return ["Too small, please retake the photo"] + BLANK

    r = read_receipt(photo)
    rows = [[i.name, i.quantity, to_dollars(i.line_total_in_cents)] for i in r.items]
    problems = r.check()
    if not r.date:
        problems.append("No date found, please type it")
    status = "Please fix: " + ", ".join(problems) if problems else "Looks good. Check it, then press Save"
    return [status, r.store, r.date or "", r.category, rows,
            to_dollars(r.subtotal_cents), to_dollars(r.tax_cents), to_dollars(r.total_cents), False]

def save_photo(photo, store, day, category, rows, subtotal, tax, total, save_anyway):
    if photo is None or not store:
        return "Read a receipt first"
    try:
        date.fromisoformat(day)
        items = [Item(name=name, quantity=int(quantity), line_total_in_cents=to_cents(price))
                 for name, quantity, price in rows if name]
    except (TypeError, ValueError):
        return "Not saved: the date must look like 2026-05-09, and every item needs a quantity and a price"
    if total is None:
        return "Not saved: please type the total"

    receipt = Receipt(store=store, date=day, category=category, items=items, subtotal_cents=to_cents(subtotal),
                      tax_cents=to_cents(tax) or 0, total_cents=to_cents(total))
    problems = receipt.check()
    if problems and not save_anyway:
        return "Not saved: " + ", ".join(problems)

    save_receipt(receipt, photo)
    update_products()
    return f"Saved: {store}, {day}, ${total:.2f}"