import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


# ==========================================
# ЧАСТИНА 1: ЛОГІКА БАЗИ ДАНИХ (БЕКЕНД)
# ==========================================
class PropertyManager:
    def __init__(self, db_name="property_management.db"):
        self.db_name = db_name

    def add_item(self, name, inventory_number, category_id, description, cost, purchase_date, photo_path=None):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO property_items (name, inventory_number, category_id, description, cost, purchase_date, photo_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (name, inventory_number, category_id, description, cost, purchase_date, photo_path))

                item_id = cursor.lastrowid

                cursor.execute('''
                    INSERT INTO history_logs (item_id, action_description)
                    VALUES (?, ?)
                ''', (item_id, f"Об'єкт внесено до системи. Вартість: {cost} грн."))

                return True, f"Майно '{name}' успішно додано!"
        except sqlite3.IntegrityError:
            return False, f"Інвентарний номер '{inventory_number}' вже існує!"

    def get_all_items(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT inventory_number, name, cost, status FROM property_items")
            return cursor.fetchall()

    def delete_item(self, inventory_number):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM property_items WHERE inventory_number = ?", (inventory_number,))
            result = cursor.fetchone()

            if result:
                cursor.execute("DELETE FROM history_logs WHERE item_id = ?", (result[0],))
                cursor.execute("DELETE FROM property_items WHERE id = ?", (result[0],))
                return True
            return False

    def get_searched_items(self, keyword):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            query = "SELECT inventory_number, name, cost, status FROM property_items WHERE name LIKE ? OR inventory_number LIKE ?"
            cursor.execute(query, (f"%{keyword}%", f"%{keyword}%"))
            return cursor.fetchall()

    # --- НОВЕ ДЛЯ БЕКЕНДУ: Агрегація даних для звіту ---
    def get_report_data(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()

            # Показники загальної кількості та суми
            cursor.execute("SELECT COUNT(*), SUM(cost) FROM property_items")
            total_items, total_cost = cursor.fetchone()
            total_cost = total_cost if total_cost else 0.0

            # Групування майна за його станом (Вимога 7)
            cursor.execute("SELECT status, COUNT(*), SUM(cost) FROM property_items GROUP BY status")
            status_breakdown = cursor.fetchall()

            return total_items, total_cost, status_breakdown


# ==========================================
# ЧАСТИНА 2: ГРАФІЧНИЙ ІНТЕРФЕЙС (ФРОНТЕНД)
# ==========================================
class PropertyGUI:
    def __init__(self, root, db_manager):
        self.db = db_manager
        self.root = root
        self.root.title("Система обліку майна")
        self.root.geometry("700x600")

        # --- БЛОК 1: Форма додавання майна ---
        input_frame = tk.LabelFrame(self.root, text="Додати нове майно", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(input_frame, text="Назва:").grid(row=0, column=0, sticky="w")
        self.entry_name = tk.Entry(input_frame, width=30)
        self.entry_name.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Інвентарний №:").grid(row=0, column=2, sticky="w")
        self.entry_inv = tk.Entry(input_frame, width=15)
        self.entry_inv.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Вартість (грн):").grid(row=1, column=0, sticky="w")
        self.entry_cost = tk.Entry(input_frame, width=15)
        self.entry_cost.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        self.btn_add = tk.Button(input_frame, text="➕ Додати майно", bg="#4CAF50", fg="white",
                                 command=self.gui_add_item)
        self.btn_add.grid(row=1, column=2, columnspan=2, sticky="we", padx=5, pady=5)

        # --- БЛОК 2: Пошук ---
        search_frame = tk.Frame(self.root)
        search_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(search_frame, text="Пошук (Назва/№):").pack(side="left", padx=5)
        self.entry_search = tk.Entry(search_frame, width=25)
        self.entry_search.pack(side="left", padx=5)

        self.btn_search = tk.Button(search_frame, text="🔍 Знайти", bg="#2196F3", fg="white",
                                    command=self.gui_search_items)
        self.btn_search.pack(side="left", padx=5)

        self.btn_reset = tk.Button(search_frame, text="❌ Скинути", command=self.gui_reset_search)
        self.btn_reset.pack(side="left", padx=5)

        # --- БЛОК 3: Таблиця (Treeview) ---
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(table_frame, columns=("inv", "name", "cost", "status"), show="headings")
        self.tree.heading("inv", text="Інвентарний №")
        self.tree.heading("name", text="Назва майна")
        self.tree.heading("cost", text="Вартість (грн)")
        self.tree.heading("status", text="Стан")

        self.tree.column("inv", width=120)
        self.tree.column("name", width=250)
        self.tree.column("cost", width=100)
        self.tree.column("status", width=100)
        self.tree.pack(fill="both", expand=True)

        # --- НОВА ПАНЕЛЬ КНОПОК ЗНИЗУ ---
        buttons_frame = tk.Frame(self.root)
        buttons_frame.pack(fill="x", padx=10, pady=10)

        # Нова кнопка звіту (Помаранчева)
        self.btn_report = tk.Button(buttons_frame, text="📊 Згенерувати звіт", bg="#FF9800", fg="white",
                                    font=("Arial", 10, "bold"), command=self.gui_generate_report)
        self.btn_report.pack(side="left", fill="x", expand=True, padx=5)

        # Кнопка видалення (Червона)
        self.btn_delete = tk.Button(buttons_frame, text="🗑️ Видалити вибране", bg="#f44336", fg="white",
                                    font=("Arial", 10, "bold"), command=self.gui_delete_item)
        self.btn_delete.pack(side="right", fill="x", expand=True, padx=5)

        self.refresh_table()

    # --- ФУНКЦІЇ ІНТЕРФЕЙСУ ---
    def gui_add_item(self):
        name = self.entry_name.get()
        inv = self.entry_inv.get()
        cost_str = self.entry_cost.get()

        if not name or not inv or not cost_str:
            messagebox.showwarning("Увага", "Заповніть всі поля!")
            return

        try:
            cost = float(cost_str)
        except ValueError:
            messagebox.showerror("Помилка", "Вартість має бути числом!")
            return

        success, message = self.db.add_item(name, inv, 1, "Додано через інтерфейс", cost, "2026-06-06")

        if success:
            messagebox.showinfo("Успіх", message)
            self.entry_name.delete(0, tk.END)
            self.entry_inv.delete(0, tk.END)
            self.entry_cost.delete(0, tk.END)
            self.refresh_table()
        else:
            messagebox.showerror("Помилка БД", message)

    def gui_delete_item(self):
        selected_row = self.tree.selection()
        if not selected_row:
            messagebox.showwarning("Увага", "Будь ласка, виберіть майно з таблиці мишкою!")
            return

        row_values = self.tree.item(selected_row, "values")
        inv_number = row_values[0]
        item_name = row_values[1]

        confirm = messagebox.askyesno("Підтвердження видалення",
                                      f"Ви впевнені, що хочете видалити:\n'{item_name}' [№ {inv_number}]?")

        if confirm:
            if self.db.delete_item(inv_number):
                messagebox.showinfo("Успіх", f"Майно '{item_name}' успішно видалено.")
                self.refresh_table()
            else:
                messagebox.showerror("Помилка", "Не вдалося видалити об'єкт з бази даних.")

    def gui_search_items(self):
        keyword = self.entry_search.get()
        if not keyword:
            self.refresh_table()
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        results = self.db.get_searched_items(keyword)
        for row in results:
            self.tree.insert("", tk.END, values=row)

        if not results:
            messagebox.showinfo("Пошук", "За вашим запитом нічого не знайдено.")

    def gui_reset_search(self):
        self.entry_search.delete(0, tk.END)
        self.refresh_table()

    # --- НОВА ФУНКЦІЯ: Відображення вікна звіту ---
    def gui_generate_report(self):
        total_items, total_cost, status_breakdown = self.db.get_report_data()

        # Формуємо текст звіту
        report_text = f"=================================\n"
        report_text += f"📊 ЗВІТ ПРО НАЯВНІСТЬ ТА ВАРТІСТЬ МАЙНА\n"
        report_text += f"=================================\n\n"
        report_text += f" Загальна кількість об'єктів: {total_items} шт.\n"
        report_text += f" Загальна вартість майна: {total_cost:,.2f} грн\n\n"
        report_text += f"Розподіл об'єктів за станом:\n"
        report_text += f"---------------------------------\n"

        for status, count, cost in status_breakdown:
            status_cost = cost if cost else 0.0
            report_text += f" 🔹 {status}: {count} шт. (на суму {status_cost:,.2f} грн)\n"

        report_text += f"================================="

        # Виводимо у спливаюче вікно
        messagebox.showinfo("Фінансово-майновий звіт установи", report_text)

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        items = self.db.get_all_items()
        for row in items:
            self.tree.insert("", tk.END, values=row)


# ==========================================
# ЗАПУСК ПРОГРАМИ ТА ГЕНЕРАЦІЯ ДАНИХ
# ==========================================
if __name__ == "__main__":
    pm = PropertyManager()

    # Генерація початкових даних
    pm.add_item("Офісне крісло Маркус", "INV-2026-010", 3, "Чорне, ергономічне", 6500.00, "2026-05-10")
    pm.add_item("Проектор Epson", "INV-2026-011", 1, "Для конференц-залу", 24000.00, "2026-04-15")
    pm.add_item("Сервер Dell PowerEdge", "INV-2026-012", 1, "Головний сервер", 155000.00, "2026-02-20")
    pm.add_item("БФП Canon", "INV-2026-013", 1, "Принтер та сканер", 12500.00, "2026-03-01")

    root = tk.Tk()
    app = PropertyGUI(root, pm)
    root.mainloop()