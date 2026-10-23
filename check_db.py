
import sqlite3

db = sqlite3.connect("shop.db")
db.row_factory = sqlite3.Row

try:
    columns = [
        row["name"]
        for row in db.execute("PRAGMA table_info(orders)")
    ]

    print("Database columns:", columns)

    if "payment_method" in columns and "payment_status" in columns:
        orders = db.execute("""
            SELECT id, payment_method, payment_status
            FROM orders
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()

        print("\nLatest orders:")
        for order in orders:
            print(dict(order))
    else:
        print("Payment columns မရှိသေးပါ။")

finally:
    db.close()
