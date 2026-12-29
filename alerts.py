import sqlite3

def get_alerts():
    alerts = []
    db = sqlite3.connect("receipts.db")
    rows = db.execute("""SELECT products.product, items.store, items.quantity, items.line_total_cents
        FROM items JOIN products ON items.name = products.name
        WHERE items.date IS NOT NULL ORDER BY items.date""").fetchall()
    db.close()

    prices = {}
    for product, store, quantity, line_total in rows:
        stores = prices.setdefault(product, {})
        stores.setdefault(store, []).append(line_total / quantity)

    for product, stores in prices.items():
        for store, history in stores.items():
            first = history[0]
            last = history[-1]
            change = (last - first) / first * 100
            if change >= 5:
                alerts.append(f"PRICE UP: {product} at {store}, ${first/100:.2f} -> ${last/100:.2f} (+{change:.0f}%)")

        if len(stores) > 1:
            latest = {store: history[-1] for store, history in stores.items()}
            cheapest = min(latest, key=latest.get)
            saving = max(latest.values()) - min(latest.values())
            alerts.append(f"CHEAPER: {product} at {cheapest}, save ${saving/100:.2f}")

    return alerts


if __name__ == "__main__":
    for alert in get_alerts():
        print(alert)