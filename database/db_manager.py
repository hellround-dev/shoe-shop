import sqlite3
from datetime import datetime
from app.config import DB_PATH


class Database:
    def __init__(self, db_path=DB_PATH):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.init_db()

    def init_db(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT UNIQUE NOT NULL,
                fio TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                name TEXT NOT NULL,
                manufacturer TEXT NOT NULL,
                size INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                description TEXT
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_date TEXT NOT NULL,
                client_fio TEXT NOT NULL,
                product_id INTEGER NOT NULL,
                product_info TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                total_price REAL NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        self.conn.commit()
        self.seed_data()

    def seed_data(self):
        self.cursor.execute("SELECT COUNT(*) FROM users")
        if self.cursor.fetchone()[0] == 0:
            users = [
                ("admin", "Иванов Иван Иванович", "Администратор"),
                ("manager", "Петрова Анна Сергеевна", "Менеджер"),
                ("client", "Сидоров Алексей Павлович", "Клиент"),
            ]
            self.cursor.executemany(
                "INSERT INTO users (login, fio, role) VALUES (?, ?, ?)", users
            )

        self.cursor.execute("SELECT COUNT(*) FROM products")
        if self.cursor.fetchone()[0] == 0:
            products = [
                ("Кроссовки", "Nike Air Max 90", "Nike", 42, 10, 12500.0, "Классические беговые кроссовки, кожа/текстиль"),
                ("Кроссовки", "Nike Air Max 90", "Nike", 43, 5, 12500.0, "Классические беговые кроссовки, кожа/текстиль"),
                ("Туфли", "Oxford Classic Black", "Ralf Ringer", 41, 8, 8900.0, "Натуральная кожа, деловой стиль"),
                ("Ботинки", "Timberland 6-Inch", "Timberland", 44, 3, 18900.0, "Водонепроницаемый нубук"),
                ("Кеды", "Vans Old Skool", "Vans", 39, 12, 7400.0, "Замша и канвас, вафельная подошва"),
                ("Сапоги", "Зимние меховые", "Ecco", 38, 0, 15200.0, "Натуральный мех, мембрана Gore-Tex"),
            ]
            self.cursor.executemany(
                """INSERT INTO products 
                (category, name, manufacturer, size, quantity, price, description) 
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                products,
            )

        self.cursor.execute("SELECT COUNT(*) FROM orders")
        if self.cursor.fetchone()[0] == 0:
            orders = [
                ("2026-12-01 14:30", "Сидоров Алексей Павлович", 1, "Nike Air Max 90 (р. 42)", 1, 12500.0, "Выдан"),
            ]
            self.cursor.executemany(
                """INSERT INTO orders 
                (order_date, client_fio, product_id, product_info, quantity, total_price, status) 
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                orders,
            )
        self.conn.commit()

    def get_user(self, login):
        self.cursor.execute("SELECT * FROM users WHERE login = ?", (login,))
        return self.cursor.fetchone()

    def get_products(self, search="", category="Все"):
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        if search:
            query += " AND (name LIKE ? OR manufacturer LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])
        if category and category != "Все":
            query += " AND category = ?"
            params.append(category)
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def get_categories(self):
        self.cursor.execute("SELECT DISTINCT category FROM products")
        return ["Все"] + [row["category"] for row in self.cursor.fetchall()]

    def add_product(self, category, name, manufacturer, size, quantity, price, description):
        self.cursor.execute(
            """INSERT INTO products (category, name, manufacturer, size, quantity, price, description)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (category, name, manufacturer, size, quantity, price, description),
        )
        self.conn.commit()

    def delete_product(self, product_id):
        self.cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.conn.commit()

    def create_order(self, client_fio, product_id, qty):
        self.cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        prod = self.cursor.fetchone()
        if not prod or prod["quantity"] < qty:
            return False, "Недостаточно товара на складе!"

        new_qty = prod["quantity"] - qty
        total = prod["price"] * qty
        info = f"{prod['name']} (р. {prod['size']})"
        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        self.cursor.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_qty, product_id))
        self.cursor.execute(
            """INSERT INTO orders (order_date, client_fio, product_id, product_info, quantity, total_price, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (now, client_fio, product_id, info, qty, total, "Новый"),
        )
        self.conn.commit()
        return True, "Заказ успешно оформлен!"

    def get_orders(self, client_fio=None):
        if client_fio:
            self.cursor.execute("SELECT * FROM orders WHERE client_fio = ? ORDER BY id DESC", (client_fio,))
        else:
            self.cursor.execute("SELECT * FROM orders ORDER BY id DESC")
        return self.cursor.fetchall()

    def update_order_status(self, order_id, status):
        self.cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        self.conn.commit()
