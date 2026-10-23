from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

import sqlite3

app = Flask(__name__)
import os
import uuid
from werkzeug.utils import secure_filename

import os
import secrets
UPLOAD_FOLDER = os.path.join(
    app.root_path, "static", "payment_proofs"
)

ALLOWED_PROOF_EXTENSIONS = {"png", "jpg", "jpeg"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_proof_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_PROOF_EXTENSIONS
    )
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

DATABASE = os.path.join(app.root_path, "shop.db")

# Demo packages only — not actual selling prices

   
PACKAGES = [
    # Passes and Bundles
    {"id": 1, "name": "Weekly Pass", "diamonds": 0, "price": 6850, "category": "pass"},
    {"id": 2, "name": "Monthly Epic Bundle", "diamonds": 0, "price": 18000, "category": "bundle"},
    {"id": 3, "name": "Weekly Elite Bundle", "diamonds": 0, "price": 3700, "category": "bundle"},
    {"id": 4, "name": "Twilight Pass", "diamonds": 0, "price": 38000, "category": "pass"},

    # 2x Recharge Event
    {"id": 5, "name": "2x Recharge - 50 + 50", "diamonds": 100, "price": 3700, "category": "event"},
    {"id": 6, "name": "2x Recharge - 150 + 150", "diamonds": 300, "price": 11000, "category": "event"},
    {"id": 7, "name": "2x Recharge - 250 + 250", "diamonds": 500, "price": 17600, "category": "event"},
    {"id": 8, "name": "2x Recharge - 500 + 500", "diamonds": 1000, "price": 36000, "category": "event"},

    # Small Diamond Packages
    {"id": 9, "name": "14 Diamonds", "diamonds": 14, "price": 1200, "category": "diamond"},
    {"id": 10, "name": "28 Diamonds", "diamonds": 28, "price": 2400, "category": "diamond"},

    # Regular Diamond Packages
    {"id": 11, "name": "86 Diamonds", "diamonds": 86, "price": 5700, "category": "diamond"},
    {"id": 12, "name": "172 Diamonds", "diamonds": 172, "price": 11400, "category": "diamond"},
    {"id": 13, "name": "257 Diamonds", "diamonds": 257, "price": 17100, "category": "diamond"},
    {"id": 14, "name": "344 Diamonds", "diamonds": 344, "price": 22800, "category": "diamond"},
    {"id": 15, "name": "429 Diamonds", "diamonds": 429, "price": 28500, "category": "diamond"},
    {"id": 16, "name": "514 Diamonds", "diamonds": 514, "price": 34200, "category": "diamond"},
    {"id": 17, "name": "600 Diamonds", "diamonds": 600, "price": 39900, "category": "diamond"},
    {"id": 18, "name": "706 Diamonds", "diamonds": 706, "price": 45600, "category": "diamond"},
    {"id": 19, "name": "878 Diamonds", "diamonds": 878, "price": 57000, "category": "diamond"},
    {"id": 20, "name": "963 Diamonds", "diamonds": 963, "price": 62700, "category": "diamond"},
    {"id": 21, "name": "1050 Diamonds", "diamonds": 1050, "price": 68400, "category": "diamond"},
    {"id": 22, "name": "1135 Diamonds", "diamonds": 1135, "price": 74100, "category": "diamond"},
    {"id": 23, "name": "1412 Diamonds", "diamonds": 1412, "price": 91200, "category": "diamond"},
    {"id": 24, "name": "1584 Diamonds", "diamonds": 1584, "price": 102600, "category": "diamond"},
    {"id": 25, "name": "1756 Diamonds", "diamonds": 1756, "price": 114000, "category": "diamond"},
    {"id": 26, "name": "2195 Diamonds", "diamonds": 2195, "price": 136800, "category": "diamond"},
    {"id": 27, "name": "2539 Diamonds", "diamonds": 2539, "price": 159600, "category": "diamond"},
    {"id": 28, "name": "2901 Diamonds", "diamonds": 2901, "price": 182400, "category": "diamond"},
    {"id": 29, "name": "3245 Diamonds", "diamonds": 3245, "price": 205200, "category": "diamond"},
    {"id": 30, "name": "3688 Diamonds", "diamonds": 3688, "price": 228000, "category": "diamond"},
    {"id": 31, "name": "4032 Diamonds", "diamonds": 4032, "price": 250800, "category": "diamond"},
    {"id": 32, "name": "4394 Diamonds", "diamonds": 4394, "price": 273600, "category": "diamond"},
    {"id": 33, "name": "4738 Diamonds", "diamonds": 4738, "price": 296400, "category": "diamond"},
    {"id": 34, "name": "5100 Diamonds", "diamonds": 5100, "price": 319200, "category": "diamond"},
    {"id": 35, "name": "5532 Diamonds", "diamonds": 5532, "price": 342000, "category": "diamond"},
    {"id": 36, "name": "6238 Diamonds", "diamonds": 6238, "price": 387600, "category": "diamond"},
    {"id": 37, "name": "7727 Diamonds", "diamonds": 7727, "price": 478800, "category": "diamond"},
    {"id": 38, "name": "9288 Diamonds", "diamonds": 9288, "price": 570000, "category": "diamond"},
    {"id": 39, "name": "11483 Diamonds", "diamonds": 11483, "price": 706800, "category": "diamond"},
    {"id": 40, "name": "12976 Diamonds", "diamonds": 12976, "price": 798000, "category": "diamond"},
]

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    try:
        columns = [
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(orders)"
            ).fetchall()
        ]

        if "payment_method" not in columns:
            db.execute(
                "ALTER TABLE orders ADD COLUMN payment_method TEXT"
            )

        if "payment_status" not in columns:
            db.execute(
                "ALTER TABLE orders ADD COLUMN payment_status TEXT DEFAULT 'DEMO_PENDING'"
            )
            
        if "payment_proof" not in columns:
            db.execute(
                "ALTER TABLE orders ADD COLUMN payment_proof TEXT"
            )


        # Diamond Package Table အသစ်ဖန်တီးခြင်း
        db.execute("""
            CREATE TABLE IF NOT EXISTS packages (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                diamonds INTEGER NOT NULL DEFAULT 0,
                price INTEGER NOT NULL,
                category TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            )
        """)

        # လက်ရှိ PACKAGES စာရင်းကို Database ထဲ
        # ပထမအကြိမ်သာ ထည့်သွင်းခြင်း
        for package in PACKAGES:
            db.execute("""
                INSERT OR IGNORE INTO packages (
                    id, name, diamonds, price, category, is_active
                )
                VALUES (?, ?, ?, ?, ?, 1)
            """, (
                package["id"],
                package["name"],
                package["diamonds"],
                package["price"],
                package["category"]
            ))

        db.commit()
    finally:
        db.close()


@app.route("/")
def home():
    db = get_db()
    try:
        packages = db.execute("""
            SELECT id, name, diamonds, price, category
            FROM packages
            WHERE is_active = 1
            ORDER BY id
        """).fetchall()

        return render_template(
            "index.html",
            packages=packages
        )
    finally:
        db.close()




@app.route("/order", methods=["POST"])

@app.route("/order", methods=["POST"])
def create_order():
    user_id = request.form.get("user_id", "").strip()
    server_id = request.form.get("server_id", "").strip()
    package_value = request.form.get("package_id", "")
    payment_method = request.form.get("payment_method", "").strip()

    payment_proof = request.files.get("payment_proof")
    saved_proof_path = None

    # User ID နှင့် Server ID စစ်ဆေးခြင်း
    if not user_id.isdigit() or not server_id.isdigit():
        return "User ID နှင့် Server ID ကို စစ်ဆေးပါ။", 400

    if len(user_id) > 30 or len(server_id) > 30:
        return "ID သည် ရှည်လွန်းနေပါသည်။", 400

    # Payment Method စစ်ဆေးခြင်း
    allowed_methods = [
        "Demo KBZPay",
        "Demo WavePay",
        "Demo Cash"
    ]

    if payment_method not in allowed_methods:
        return "Demo Payment Method ကို ရွေးပေးပါ။", 400

    # Package စစ်ဆေးခြင်း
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

    # Screenshot သိမ်းခြင်း
    if payment_proof and payment_proof.filename:
        if not allowed_proof_file(payment_proof.filename):
            return "PNG သို့မဟုတ် JPG Screenshot ကိုသာ တင်ပါ။", 400

        payment_proof.seek(0, os.SEEK_END)
        file_size = payment_proof.tell()
        payment_proof.seek(0)

        if file_size > 3 * 1024 * 1024:
            return "Screenshot ဖိုင်သည် 3MB ထက် မကြီးရပါ။", 400

        safe_filename = secure_filename(payment_proof.filename)

        if "." not in safe_filename:
            return "ဖိုင်အမည် မမှန်ကန်ပါ။", 400

        extension = safe_filename.rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{extension}"

        payment_proof.save(
            os.path.join(UPLOAD_FOLDER, filename)
        )

        saved_proof_path = f"payment_proofs/{filename}"

    # Database ထဲသိမ်းခြင်း
    db = get_db()

    # Database ထဲသိမ်းခြင်း
    db = get_db()

    try:
        cursor = db.execute("""
            INSERT INTO orders (
                user_id,
                server_id,
                package_id,
                amount,
                status,
                payment_method,
                payment_status,
                payment_proof
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            server_id,
            package_id,
            package["price"],
            "PENDING",
            payment_method,
            "DEMO_PENDING",
            saved_proof_path
        ))

        db.commit()
        order_id = cursor.lastrowid

    except sqlite3.Error:
        db.rollback()
        app.logger.exception("Order database error")
        return "Order သိမ်းဆည်းရာတွင် အမှားဖြစ်နေပါသည်။", 500

    finally:
        db.close()

    return redirect(url_for(
        "order_confirmation",
        order_id=order_id
    ))


@app.route("/order/<int:order_id>/confirmation")
def order_confirmation(order_id):
    db = get_db()
    try:
        order = db.execute("""
            SELECT
                orders.id,
                orders.user_id,
                orders.server_id,
                orders.package_id,
                orders.amount,
                orders.status,
                orders.payment_method,
                orders.payment_status,
                packages.name AS package_name
            FROM orders
            LEFT JOIN packages
                ON orders.package_id = packages.id
            WHERE orders.id = ?
        """, (order_id,)).fetchone()

        if order is None:
            return "Order မတွေ့ပါ။", 404

        return render_template(
            "order_confirmation.html",
            order=order
        )

    finally:
        db.close()




@app.route("/admin/order/<int:order_id>/status", methods=["POST"])
def update_order_status(order_id):
    if not session.get("admin_id"):
        return redirect(url_for("admin_login"))

    new_status = request.form.get("status", "").upper()

    if new_status not in ("PENDING", "COMPLETED", "CANCELLED"):
        return redirect(url_for("admin"))

    db = get_db()
    try:
        db.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            (new_status, order_id)
        )
        db.commit()
    except sqlite3.Error:
        db.rollback()
        app.logger.exception("Order status update failed")
        return "Order Status ပြောင်းရာတွင် အမှားဖြစ်နေပါသည်။", 500
    finally:
        db.close()

    return redirect(url_for("admin"))



    
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db = get_db()
        try:
            admin_user = db.execute(
                "SELECT * FROM admins WHERE username = ?",
                (username,)
            ).fetchone()
        finally:
            db.close()

        if admin_user and check_password_hash(
            admin_user["password_hash"], password
        ):
            session.clear()
            session["admin_id"] = admin_user["id"]
            return redirect(url_for("admin"))

        error = "Username သို့မဟုတ် Password မှားနေပါတယ်။"

    return render_template("login.html", error=error)


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login"))

    session.clear()
    return redirect(url_for("admin_login"))



@app.route("/admin/package/<int:package_id>/edit", methods=["POST"])
def edit_package(package_id):
    if not session.get("admin_id"):
        return redirect(url_for("admin_login"))

    name = request.form.get("name", "").strip()
    diamonds_text = request.form.get("diamonds", "").strip()
    price_text = request.form.get("price", "").strip()

    if not name or not diamonds_text.isdigit() or not price_text.isdigit():
        return "Package အချက်အလက်ကို မှန်ကန်စွာ ဖြည့်ပါ။", 400

    diamonds = int(diamonds_text)
    price = int(price_text)

    if diamonds < 0 or price <= 0:
        return "Diamond နှင့် ဈေးနှုန်းကို စစ်ဆေးပါ။", 400

    db = get_db()
    try:
        result = db.execute("""
            UPDATE packages
            SET name = ?, diamonds = ?, price = ?
            WHERE id = ?
        """, (name, diamonds, price, package_id))

        if result.rowcount == 0:
            return "Package ကို ရှာမတွေ့ပါ။", 404

        db.commit()

    except sqlite3.Error:
        db.rollback()
        app.logger.exception("Package update failed")
        return "Package ပြင်ဆင်ရာတွင် အမှားဖြစ်နေပါသည်။", 500

    finally:
        db.close()

    return redirect(url_for("admin"))


@app.route("/admin")
def admin():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login"))

    db = get_db()

    try:
        columns = [
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(orders)"
            ).fetchall()
        ]

        required = [
            "id", "user_id", "server_id", "package_id",
            "amount", "status", "payment_method",
            "payment_status", "payment_proof"
        ]

        missing = [
            name for name in required if name not in columns
        ]

        if missing:
            return (
                "Database columns မရှိတော့ပါ: "
                + ", ".join(missing),
                500
            )

        orders = db.execute("""
            SELECT id, user_id, server_id, package_id,
                   amount, status, payment_method,
                   payment_status, payment_proof
            FROM orders
            ORDER BY id DESC
        """).fetchall()

        packages = db.execute("""
            SELECT id, name, diamonds, price
            FROM packages
            ORDER BY id
        """).fetchall()

        return render_template(
            "admin.html",
            orders=orders,
            packages=packages
        )

    finally:
        db.close()


print("Total packages:", len(PACKAGES))
print("Package names:", [p["name"] for p in PACKAGES])



@app.route("/track", methods=["GET", "POST"])
def track_order():
    order = None
    error = None

    if request.method == "POST":
        order_id = request.form.get("order_id", "").strip()

        if not order_id.isdigit():
            error = "Order ID ကို မှန်ကန်စွာ ဖြည့်ပါ။"
        else:
            conn = get_db()

            order_row = conn.execute(
                """
                SELECT id, package_id, amount, status, payment_status
                FROM orders
                WHERE id = ?
                """,
                (int(order_id),)
            ).fetchone()

            conn.close()

            if order_row is None:
                error = "ဒီ Order ID ကို ရှာမတွေ့ပါ။"
            else:
                order = dict(order_row)

                # Package ID နဲ့ Package Name ကို ချိတ်ဆက်ခြင်း
                order["package_name"] = str(order["package_id"])

                for package in PACKAGES:
                    package_id = package.get(
                        "id",
                        package.get("package_id", package.get("value"))
                    )

                    if str(package_id) == str(order["package_id"]):
                        order["package_name"] = package.get(
                            "name",
                            package.get(
                                "package_name",
                                package.get("title", order["package_name"])
                            )
                        )
                        break

    return render_template(
        "track.html",
        order=order,
        error=error
    )
    
@app.route("/history", methods=["GET", "POST"])
def order_history():
    orders = []
    error = None

    if request.method == "POST":
        user_id = request.form.get("user_id", "").strip()
        server_id = request.form.get("server_id", "").strip()

        if not user_id.isdigit() or not server_id.isdigit():
            error = "Player ID နဲ့ Server ID ကို မှန်ကန်စွာ ဖြည့်ပါ။"
        else:
            conn = get_db()

            rows = conn.execute(
                """
                SELECT id, package_id, amount, status, payment_status
                FROM orders
                WHERE user_id = ? AND server_id = ?
                ORDER BY id DESC
                """,
                (user_id, server_id)
            ).fetchall()

            conn.close()

            for row in rows:
                order = dict(row)
                order["package_name"] = str(order["package_id"])

                for package in PACKAGES:
                    if not isinstance(package, dict):
                        continue

                    package_id = package.get(
                        "id",
                        package.get(
                            "package_id",
                            package.get("value")
                        )
                    )

                    if str(package_id) == str(order["package_id"]):
                        order["package_name"] = package.get(
                            "name",
                            package.get(
                                "package_name",
                                package.get("title", order["package_name"])
                            )
                        )
                        break

                orders.append(order)

            if not orders:
                error = "ဒီ Player ID နဲ့ Server ID အတွက် Order မတွေ့ပါ။"

    return render_template(
        "order_history.html",
        orders=orders,
        error=error
    )

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)

