import tkinter as tk
from tkinter import ttk, messagebox


class OrderDialog(tk.Toplevel):
    def __init__(self, parent, db, current_user, product_data, on_success):
        super().__init__(parent)
        self.db = db
        self.current_user = current_user
        self.prod_id, self.name, self.size, self.stock = product_data
        self.on_success = on_success

        self.title("Оформление заказа")
        self.geometry("320x180")
        self.transient(parent)
        self.grab_set()
        self.build_ui()

    def build_ui(self):
        ttk.Label(
            self, text=f"{self.name} (Размер: {self.size})", font=("Helvetica", 12, "bold")
        ).pack(pady=(15, 5))
        ttk.Label(self, text=f"Доступно на складе: {self.stock} шт.").pack()

        qty_frame = ttk.Frame(self)
        qty_frame.pack(pady=10)
        ttk.Label(qty_frame, text="Количество:").pack(side="left", padx=5)

        self.qty_spin = ttk.Spinbox(qty_frame, from_=1, to=self.stock, width=5)
        self.qty_spin.set(1)
        self.qty_spin.pack(side="left")

        ttk.Button(self, text="Подтвердить заказ", command=self.confirm).pack(pady=5)

    def confirm(self):
        try:
            qty = int(self.qty_spin.get())
            if qty < 1 or qty > self.stock:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Укажите корректное количество!", parent=self)
            return

        success, msg = self.db.create_order(self.current_user["fio"], self.prod_id, qty)
        if success:
            messagebox.showinfo("Успех", msg, parent=self)
            self.destroy()
            self.on_success()
        else:
            messagebox.showerror("Ошибка", msg, parent=self)


class AddProductDialog(tk.Toplevel):
    def __init__(self, parent, db, on_success):
        super().__init__(parent)
        self.db = db
        self.on_success = on_success

        self.title("Новый товар")
        self.geometry("360x360")
        self.transient(parent)
        self.grab_set()
        self.entries = {}
        self.build_ui()

    def build_ui(self):
        fields = [
            ("Категория:", "Кроссовки"),
            ("Название модели:", ""),
            ("Производитель:", ""),
            ("Размер:", "42"),
            ("Количество:", "5"),
            ("Цена (₽):", "9900"),
            ("Описание:", ""),
        ]

        for label_text, default in fields:
            row = ttk.Frame(self)
            row.pack(fill="x", padx=20, pady=5)
            ttk.Label(row, text=label_text, width=16).pack(side="left")
            ent = ttk.Entry(row)
            ent.insert(0, default)
            ent.pack(side="right", expand=True, fill="x")
            self.entries[label_text] = ent

        ttk.Button(self, text="Сохранить товар", command=self.save).pack(pady=15)

    def save(self):
        try:
            cat = self.entries["Категория:"].get().strip()
            name = self.entries["Название модели:"].get().strip()
            manuf = self.entries["Производитель:"].get().strip()
            size = int(self.entries["Размер:"].get())
            qty = int(self.entries["Количество:"].get())
            price = float(self.entries["Цена (₽):"].get())
            desc = self.entries["Описание:"].get().strip()

            if not (cat and name and manuf):
                raise ValueError("Заполните текстовые поля")

            self.db.add_product(cat, name, manuf, size, qty, price, desc)
            self.destroy()
            self.on_success()
        except ValueError:
            messagebox.showerror(
                "Ошибка", "Проверьте правильность числовых полей и заполнение формы!", parent=self
            )
