# database.py
import sqlite3

DB_FILE = "orders.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_code TEXT UNIQUE,
            user_id INTEGER,
            username TEXT,
            items TEXT,
            total INTEGER,
            comment TEXT,
            status TEXT,
            wait_time TEXT,
            decline_reason TEXT
        )
    """)
    conn.commit()
    conn.close()

def create_order(order_code, user_id, username, items, total, comment):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO orders (order_code, user_id, username, items, total, comment, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (order_code, user_id, username, items, total, comment, "На рассмотрении"))
    conn.commit()
    conn.close()

def update_order_status(order_code, status=None, wait_time=None, reason=None):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if status == "Принят":
        cursor.execute("""
            UPDATE orders SET status=?, wait_time=? WHERE order_code=?
        """, (status, wait_time, order_code))
    elif status == "Отклонён":
        cursor.execute("""
            UPDATE orders SET status=?, decline_reason=? WHERE order_code=?
        """, (status, reason, order_code))
    else:
        cursor.execute("""
            UPDATE orders SET status=? WHERE order_code=?
        """, (status, order_code))
    conn.commit()
    conn.close()

def get_last_user_order(user_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT order_code, status, decline_reason, wait_time
        FROM orders
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT 1
    """, (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row

def get_order_by_code(order_code):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM orders WHERE order_code=?
    """, (order_code,))
    row = cursor.fetchone()
    conn.close()
    return row
