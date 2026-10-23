
from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)
DATABASE = "shop.db"

# Demo packages only — not actual selling prices
PACKAGES = [
    {"id": 1, "diamonds": 86, "price": 3000},
    {"id": 2, "diamonds": 172, "price": 6000},
    {"id": 3, "diamonds": 257, "price": 9000},
    {"id": 4, "diamonds": 514, "price": 18000},
]


def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    try:
        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                server_id TEXT NOT NULL,
                package_id INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending'
            )
        """)
        db.commit()
    finally:
        db.close()


@app.route("/")
def home():
    return render_template("index.html", packages=PACKAGES)


@app.route("/order", methods=["POST"])
def create_order():
    user_id = request.form.get("user_id", "").strip()
    server_id = request.form.get("server_id", "").strip()
    package_value = request.form.get("package_id", "")

    if not user_id.isdigit() or not server_id.isdigit():
        return "User ID နှင့် Server ID ကို စစ်ဆေးပါ။", 400

    if len(user_id) > 30 or len(server_id) > 30:
        return "ID သည် ရှည်လွန်းနေပါသည်။", 400

    try:
        package_id = int(package_value)
    except (ValueError, TypeError):
        return "Package ကို မှန်ကန်စွာ ရွေးချယ်ပါ။", 400

    package = next(
        (p for p in PACKAGES if p["id"] == package_id),
        None
    )

    if package is None:
        return "Package မတွေ့ပါ။", 400

    db = get_db()

    try:
        cursor = db.execute(
            """
            INSERT INTO orders
                (user_id, server_id, package_id, amount)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, server_id, package_id, package["price"])
        )

        order_id = cursor.lastrowid
        db.commit()

    finally:
        db.close()

    return render_template(
        "success.html",
        order_id=order_id
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

