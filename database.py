import hashlib
import sqlite3
import uuid
from pathlib import Path

def connect():
    db = sqlite3.connect("receipts.db")
    db.execute("""CREATE TABLE IF NOT EXISTS expenses
        (id TEXT PRIMARY KEY, store TEXT, date TEXT, total_cents INTEGER, category TEXT, source TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS items
        (photo TEXT, store TEXT, date TEXT, name TEXT, quantity INTEGER, line_total_cents INTEGER)""")
    db.execute("CREATE TABLE IF NOT EXISTS products (name TEXT PRIMARY KEY, product TEXT)")
    return db

def save_receipt(receipt, path):
    photo = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    store = receipt.store.upper()
    db = connect()
    db.execute("INSERT OR REPLACE INTO expenses VALUES (?, ?, ?, ?, ?, ?)",
        (photo, store, receipt.date, receipt.total_cents, receipt.category, "receipt"))
    db.execute("DELETE FROM items WHERE photo = ?", (photo,))
    for item in receipt.items:
        db.execute("INSERT INTO items VALUES (?, ?, ?, ?, ?, ?)",
            (photo, store, receipt.date, item.name.upper(), item.quantity, item.line_total_in_cents))
    db.commit()
    db.close()

def save_expense(expense):
    db = connect()
    db.execute("INSERT INTO expenses VALUES (?, ?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), expense.store.upper(), expense.date, expense.total_cents, expense.category, "typed"))
    db.commit()
    db.close()

def delete_expense(expense_id):
    db = connect()
    db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.execute("DELETE FROM items WHERE photo = ?", (expense_id,))
    db.commit()
    db.close()