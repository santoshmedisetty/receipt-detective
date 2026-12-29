import sqlite3
from matcher import match_product

def update_products():
    db = sqlite3.connect("receipts.db")
    db.execute("CREATE TABLE IF NOT EXISTS products (name TEXT PRIMARY KEY, product TEXT)")

    names = db.execute("""SELECT name FROM items
        WHERE line_total_cents > 0 AND name NOT IN (SELECT name FROM products)
        GROUP BY name ORDER BY MIN(rowid)""").fetchall()

    for (name,) in names:
        known = [row[0] for row in db.execute("SELECT DISTINCT product FROM products")]
        product = match_product(name, known)

        if product is None:
            product = name

        db.execute("INSERT INTO products VALUES (?, ?)", (name, product))
        if name != product:
            print(name, "->", product)

    db.commit()
    db.close()

if __name__ == "__main__":
    update_products()