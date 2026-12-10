import tkinter as tk
from tkinter import ttk, messagebox
from app.config import APP_TITLE, WINDOW_SIZE, MIN_WINDOW_SIZE, RESOURCES_DIR
from app.dialogs import OrderDialog, AddProductDialog
from database import Database


class ShoeStoreApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(*MIN_WINDOW_SIZE)

        self.set_window_icon()

        self.style = ttk.Style()
        if "aqua" in self.style.theme_names():
            self.style.theme_use("aqua")
        else:
            self.style.theme_use("clam")

        self.style.configure("Treeview", rowheight=28, font=("Helvetica", 12))
        self.style.configure("Treeview.Heading", font=("Helvetica", 12, "bold"))

        self.db = Database()
        self.current_user = None
        self.show_login_screen()

    def set_window_icon(self):
        icon_path = RESOURCES_DIR / "icon.png"
        if icon_path.exists():
            try:
                img = tk.PhotoImage(file=str(icon_path))
                self.root.iconphoto(False, img)
            except tk.TclError:
                pass

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # --- ЭКРАН АВТОРИЗАЦИИ ---
    def show_login_screen(self):
        self.clear_window()
        self.current_user = None

        frame = ttk.Frame(self.root, padding=40)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(frame, text="Вход в систему", font=("Helvetica", 20, "bold")).pack(pady=(0, 20))
        ttk.Label(frame, text="Введите логин (admin, manager, client):").pack(anchor="w")

        self.login_entry = ttk.Entry(frame, width=30, font=("Helvetica", 13))
        self.login_entry.pack(pady=(5, 15))
        self.login_entry.focus()
        self.login_entry.bind("<Return>", lambda e: self.login())

        ttk.Button(frame, text="Войти по логину", command=self.login, width=25).pack(pady=5)
        ttk.Button(frame, text="Продолжить как Гость", command=self.login_guest, width=25).pack(pady=5)

    def login(self):
        login_text = self.login_entry.get().strip()
        if not login_text:
            messagebox.showwarning("Внимание", "Введите логин!")
            return

        user = self.db.get_user(login_text)
        if user:
            self.current_user = dict(user)
            self.show_main_screen()
        else:
            messagebox.showerror("Ошибка", "Пользователь с таким логином не найден.")

    def login_guest(self):
        self.current_user = {"login": "guest", "fio": "Гость", "role": "Гость"}
        self.show_main_screen()

    # --- ГЛАВНЫЙ ЭКРАН ---
    def show_main_screen(self):
        self.clear_window()
        role = self.current_user["role"]

        top_bar = ttk.Frame(self.root, padding=(15, 10))
        top_bar.pack(fill="x")

        user_info = f"Пользователь: {self.current_user['fio']}  |  Роль: {role}"
        ttk.Label(top_bar, text=user_info, font=("Helvetica", 12, "bold")).pack(side="left")
        ttk.Button(top_bar, text="Выйти", command=self.show_login_screen).pack(side="right")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.tab_catalog = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_catalog, text="Каталог обуви")
        self.build_catalog_tab()

        if role != "Гость":
            self.tab_orders = ttk.Frame(self.notebook, padding=10)
            tab_title = "Мои заказы" if role == "Клиент" else "Журнал заказов"
            self.notebook.add(self.tab_orders, text=tab_title)
            self.build_orders_tab()

    # --- ВКЛАДКА КАТАЛОГА ---
    def build_catalog_tab(self):
        role = self.current_user["role"]

        filter_frame = ttk.Frame(self.tab_catalog)
        filter_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(filter_frame, text="Поиск:").pack(side="left", padx=(0, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(filter_frame, textvariable=self.search_var, width=25)
        search_entry.pack(side="left", padx=(0, 15))

        ttk.Label(filter_frame, text="Категория:").pack(side="left", padx=(0, 5))
        self.cat_var = tk.StringVar(value="Все")
        self.cat_combo = ttk.Combobox(
            filter_frame, textvariable=self.cat_var, values=self.db.get_categories(), state="readonly", width=15
        )
        self.cat_combo.pack(side="left", padx=(0, 15))

        btn_filter = ttk.Button(filter_frame, text="Применить", command=self.refresh_catalog)
        btn_filter.pack(side="left")

        if role == "Гость":
            search_entry.configure(state="disabled")
            self.cat_combo.configure(state="disabled")
            btn_filter.configure(state="disabled")
            ttk.Label(filter_frame, text="(Войдите для поиска и заказа)", foreground="gray").pack(side="left", padx=10)

        columns = ("id", "category", "name", "manufacturer", "size", "quantity", "price", "description")
        self.tree_catalog = ttk.Treeview(self.tab_catalog, columns=columns, show="headings", selectmode="browse")

        headers = {
            "id": ("ID", 40),
            "category": ("Категория", 100),
            "name": ("Модель", 160),
            "manufacturer": ("Бренд", 100),
            "size": ("Размер", 65),
            "quantity": ("Остаток", 70),
            "price": ("Цена (₽)", 85),
            "description": ("Описание", 230),
        }
        for col, (text, width) in headers.items():
            self.tree_catalog.heading(col, text=text)
            self.tree_catalog.column(col, width=width, anchor="center" if col in ("id", "size", "quantity", "price") else "w")

        self.tree_catalog.pack(fill="both", expand=True)

        action_frame = ttk.Frame(self.tab_catalog)
        action_frame.pack(fill="x", pady=(10, 0))

        if role in ("Клиент", "Менеджер", "Администратор"):
            ttk.Button(action_frame, text="Оформить заказ на выбранную модель", command=self.open_order_dialog).pack(side="left")

        if role == "Администратор":
            ttk.Button(action_frame, text="Удалить товар", command=self.delete_selected_product).pack(side="right", padx=(5, 0))
            ttk.Button(action_frame, text="+ Добавить товар", command=self.open_add_product_dialog).pack(side="right")

        self.refresh_catalog()

    def refresh_catalog(self):
        for item in self.tree_catalog.get_children():
            self.tree_catalog.delete(item)

        products = self.db.get_products(self.search_var.get().strip(), self.cat_var.get())
        for p in products:
            self.tree_catalog.insert(
                "", "end",
                values=(p["id"], p["category"], p["name"], p["manufacturer"], p["size"], p["quantity"], f"{p['price']:.2f}", p["description"])
            )

    def open_order_dialog(self):
        selected = self.tree_catalog.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пару обуви из таблицы!")
            return

        values = self.tree_catalog.item(selected, "values")
        prod_id, name, size, stock = int(values[0]), values[2], values[4], int(values[5])

        if stock <= 0:
            messagebox.showerror("Нет в наличии", "К сожалению, этот размер закончился.")
            return

        def on_order_created():
            self.refresh_catalog()
            self.refresh_orders()

        OrderDialog(self.root, self.db, self.current_user, (prod_id, name, size, stock), on_order_created)

    def open_add_product_dialog(self):
        def on_product_added():
            self.cat_combo["values"] = self.db.get_categories()
            self.refresh_catalog()

        AddProductDialog(self.root, self.db, on_product_added)

    def delete_selected_product(self):
        selected = self.tree_catalog.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите товар для удаления!")
            return
        prod_id = int(self.tree_catalog.item(selected, "values")[0])
        if messagebox.askyesno("Подтверждение", "Удалить выбранную позицию из базы?"):
            self.db.delete_product(prod_id)
            self.refresh_catalog()

    # --- ВКЛАДКА ЗАКАЗОВ ---
    def build_orders_tab(self):
        role = self.current_user["role"]

        columns = ("id", "date", "client", "product", "qty", "total", "status")
        self.tree_orders = ttk.Treeview(self.tab_orders, columns=columns, show="headings", selectmode="browse")

        headers = {
            "id": ("№", 45),
            "date": ("Дата заказа", 130),
            "client": ("ФИО Клиента", 200),
            "product": ("Товар и размер", 200),
            "qty": ("Кол-во", 65),
            "total": ("Сумма (₽)", 95),
            "status": ("Статус", 110),
        }
        for col, (text, width) in headers.items():
            self.tree_orders.heading(col, text=text)
            self.tree_orders.column(col, width=width, anchor="center" if col in ("id", "qty", "total", "status") else "w")

        self.tree_orders.pack(fill="both", expand=True)

        if role in ("Менеджер", "Администратор"):
            ctrl_frame = ttk.Frame(self.tab_orders)
            ctrl_frame.pack(fill="x", pady=(10, 0))
            ttk.Label(ctrl_frame, text="Изменить статус выбранного заказа:").pack(side="left", padx=(0, 10))
            for st in ("Новый", "В сборке", "Выдан", "Отменен"):
                ttk.Button(ctrl_frame, text=st, command=lambda s=st: self.change_status(s)).pack(side="left", padx=3)

        self.refresh_orders()

    def refresh_orders(self):
        if not hasattr(self, "tree_orders"):
            return
        for item in self.tree_orders.get_children():
            self.tree_orders.delete(item)

        role = self.current_user["role"]

        orders = self.db.get_orders(self.current_user["fio"] if role == "Клиент" else None)
        for o in orders:
            self.tree_orders.insert(
                "", "end",
                values=(
                o["id"], o["order_date"], o["client_fio"], o["product_info"], o["quantity"], f"{o['total_price']:.2f}",
                o["status"])
            )

    def change_status(self, new_status):
        selected = self.tree_orders.selection()

        if not selected:
            messagebox.showwarning("Внимание", "Выберите заказ из списка!")
            return

        order_id = int(self.tree_orders.item(selected, "values")[0])

        self.db.update_order_status(order_id, new_status)
        self.refresh_orders()