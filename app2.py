import sqlite3
import hashlib
import re

DB = "mz_tk.db"


# إنشاء قاعدة البيانات والجداول
def init_db():
    con = sqlite3.connect(DB)

    con.execute("""
        CREATE TABLE IF NOT EXISTS users(
            phone TEXT PRIMARY KEY,
            email TEXT UNIQUE,
            password TEXT,
            first_name TEXT,
            last_name TEXT,
            age INTEGER,
            location TEXT,
            cafe_name TEXT,
            cafe_map TEXT,
            long_counter TEXT,
            business_name TEXT,
            desc TEXT,
            plan_days INTEGER DEFAULT 15
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_no INTEGER,
            name TEXT,
            item TEXT,
            status TEXT DEFAULT 'pending'
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS menu(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL
        )
    """)

    # إضافة قائمة المشروبات إذا كانت فارغة
    if con.execute("SELECT COUNT(*) FROM menu").fetchone()[0] == 0:
        items = [
            ("قهوة", 10),
            ("أتاي", 8),
            ("عصير", 15)
        ]

        for i in range(4, 41):
            items.append((f"مشروب {i}", 10 + i))

        con.executemany(
            "INSERT INTO menu(name, price) VALUES (?, ?)",
            items
        )

    con.commit()
    con.close()


init_db()


# تشفير كلمة السر
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# التحقق من وجود المستخدم
def check_user_exists(phone):
    con = sqlite3.connect(DB)
    exists = con.execute(
        "SELECT 1 FROM users WHERE phone=?",
        (phone,)
    ).fetchone()
    con.close()
    return bool(exists)


# إنشاء حساب جديد
def create_user(data):
    phone = data["phone"]

    if not re.fullmatch(r"\d{10}", phone):
        return False, "رقم الهاتف يجب أن يتكون من 10 أرقام"

    if len(data["password"]) < 8:
        return False, "كلمة السر يجب أن تحتوي على 8 أحرف على الأقل"

    if data["password"] != data["confirm_password"]:
        return False, "كلمتا السر غير متطابقتين"

    if check_user_exists(phone):
        return False, "رقم الهاتف موجود مسبقاً"

    hashed = hash_password(data["password"])

    con = sqlite3.connect(DB)

    try:
        con.execute("""
            INSERT INTO users(
                phone,
                email,
                password,
                first_name,
                last_name,
                age,
                location,
                cafe_name,
                cafe_map,
                long_counter,
                business_name,
                desc
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            phone,
            data["email"],
            hashed,
            data["first_name"],
            data["last_name"],
            data["age"],
            data["location"],
            data["cafe_name"],
            data["cafe_map"],
            data["long_counter"],
            data["business_name"],
            data["desc"]
        ))

        con.commit()
        return True, "تم إنشاء الحساب"

    except sqlite3.IntegrityError:
        return False, "البريد الإلكتروني مستخدم مسبقاً"

    finally:
        con.close()


# تسجيل الدخول
def validate_user(phone, password):
    con = sqlite3.connect(DB)

    row = con.execute(
        "SELECT password FROM users WHERE phone=?",
        (phone,)
    ).fetchone()

    con.close()

    if row is None:
        return False

    return hash_password(password) == row[0]