import sqlite3
import pandas as pd

def run(query, values=()):
    db = sqlite3.connect("receipts.db")
    table = pd.read_sql_query(query, db, params=values)
    db.close()
    return table

def months():
    table = run("SELECT DISTINCT SUBSTR(date, 1, 7) AS month FROM expenses WHERE date IS NOT NULL ORDER BY month DESC")
    return table["month"].tolist()

def summary(month="All"):
    table = run("""SELECT SUM(total_cents) / 100.0 AS spent, COUNT(*) AS number FROM expenses
        WHERE ? IN ('All', SUBSTR(date, 1, 7))""", (month,))
    spent = table["spent"][0] or 0
    return f"## ${spent:.2f} spent across {table['number'][0]} expenses (tax included)"

def spending_by_category(month="All"):
    table = run("""SELECT category, SUM(total_cents) / 100.0 AS spent FROM expenses
        WHERE ? IN ('All', SUBSTR(date, 1, 7))
        GROUP BY category ORDER BY spent DESC""", (month,))
    return None if table.empty else table

def spending_by_month():
    table = run("""SELECT SUBSTR(date, 1, 7) AS month, SUM(total_cents) / 100.0 AS spent
        FROM expenses WHERE date IS NOT NULL GROUP BY month ORDER BY month""")
    return None if table.empty else table

def spending(start, end):
    table = run("""SELECT store, category, total_cents / 100.0 AS total
        FROM expenses WHERE date BETWEEN ? AND ?""", (start, end))
    if table.empty:
        return "No expenses in these dates"
    return {
        "total": round(table["total"].sum(), 2),
        "by_category": table.groupby("category")["total"].sum().round(2).to_dict(),
        "by_store": table.groupby("store")["total"].sum().round(2).to_dict(),
    }

def price_chart(product):
    table = run("""SELECT items.date || ' ' || SUBSTR(items.store, 1, 8) AS purchase,
            AVG(items.line_total_cents / 100.0 / items.quantity) AS price
        FROM items JOIN products ON items.name = products.name
        WHERE products.product = ? AND items.date IS NOT NULL
        GROUP BY items.date, items.store ORDER BY items.date""", (product,))
    return None if table.empty else table

def tracked_products():
    table = run("""SELECT products.product FROM items JOIN products ON items.name = products.name
        WHERE items.date IS NOT NULL
        GROUP BY products.product HAVING COUNT(DISTINCT items.date) > 1""")
    return table["product"].tolist()

def all_expenses():
    return run("""SELECT id, date, store, total_cents / 100.0 AS total, category, source
        FROM expenses ORDER BY date DESC""")