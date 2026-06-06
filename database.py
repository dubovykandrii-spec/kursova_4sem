import sqlite3


def init_db():
    conn = sqlite3.connect('property_management.db')
    cursor = conn.cursor()

    # Вимога 5: Керування категоріями (з підтримкою ієрархії через parent_id)
    cursor.execute('''CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        parent_id INTEGER,
        FOREIGN KEY(parent_id) REFERENCES categories(id)
    )''')

    # Вимоги 1 та 2: Додавання майна та обов'язкові поля
    cursor.execute('''CREATE TABLE IF NOT EXISTS property_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        inventory_number TEXT UNIQUE NOT NULL, -- Вимога 2.2: Унікальність
        category_id INTEGER,
        description TEXT,
        cost REAL,
        purchase_date TEXT,
        photo_path TEXT, -- Вимога 1.3: Шлях до фото
        status TEXT DEFAULT 'Активне', -- Вимога 6: Моніторинг стану
        FOREIGN KEY(category_id) REFERENCES categories(id)
    )''')

    # Вимога 2.3: Відстеження історії змін
    cursor.execute('''CREATE TABLE IF NOT EXISTS history_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_id INTEGER,
        change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        action_description TEXT,
        FOREIGN KEY(item_id) REFERENCES property_items(id)
    )''')

    conn.commit()
    conn.close()
    print("Базу даних для системи обліку майна успішно створено!")


if __name__ == "__main__":
    init_db()