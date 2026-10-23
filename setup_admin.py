
import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

username = input("Admin username: ").strip()
password = getpass("Admin password: ")

if not username or len(password) < 12:
    print("Username ထည့်ပါ။ Password အနည်းဆုံး 12 လုံး ရှိရပါမယ်။")
    raise SystemExit

db = sqlite3.connect("shop.db")

try:
    db.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    db.execute("""
        INSERT INTO admins (username, password_hash)
        VALUES (?, ?)
    """, (username, generate_password_hash(password)))

    db.commit()
    print("Admin account ဖန်တီးပြီးပါပြီ။")

except sqlite3.IntegrityError:
    print("ဒီ username ရှိပြီးသားပါ။")

finally:
    db.close()
