import sqlite3

def price_history(name):
    db = sqlite3.connect("receipts.db")
    rows = db.execute("""SELECT items.date, items.store, items.quantity, items.line_total_cents
        FROM items JOIN products ON items.name = products.name
        WHERE products.product = ? AND items.date IS NOT NULL
        ORDER BY items.date""", (name,)).fetchall()
    db.close()
    return [(date, store, round(total / quantity / 100, 2)) for date, store, quantity, total in rows]


def all_products():
    db = sqlite3.connect("receipts.db")
    rows = db.execute("SELECT DISTINCT product FROM products").fetchall()
    db.close()
    return [row[0] for row in rows]