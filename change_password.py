
import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

username = input("Admin username: ").strip()
new_password = getpass("New password (at least 6 characters): ")

if not username or len(new_password) < 6:
    print("Username ထည့်ပါ။ Password အနည်းဆုံး 6 လုံး ရှိရပါမယ်။")
    raise SystemExit

db = sqlite3.connect("shop.db")

try:
    cursor = db.execute(
        "UPDATE admins SET password_hash = ? WHERE username = ?",
        (generate_password_hash(new_password), username)
    )
    db.commit()

    if cursor.rowcount > 0:
        print("Password ပြောင်းပြီးပါပြီ။")
    else:
        print("ဒီ username ကို Admin database မှာ မတွေ့ပါ။")
finally:
    db.close()
