import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "pharmacy_db",
    "user": "pharmacy_user",
    "password": "pharmacy_pass",
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

DDL = """
CREATE TABLE IF NOT EXISTS medicines (
    medicine_id      SERIAL PRIMARY KEY,
    reg_number       VARCHAR(20)   NOT NULL UNIQUE,
    name             VARCHAR(150)  NOT NULL,
    manufacture_date DATE          NOT NULL,
    shelf_life_days  INTEGER       NOT NULL CHECK (shelf_life_days > 0),
    med_group        VARCHAR(30)   NOT NULL
                     CHECK (med_group IN ('протизапальне','знеболююче','вітаміни')),
    price            NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    prescription     BOOLEAN       NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id    SERIAL PRIMARY KEY,
    name           VARCHAR(200) NOT NULL,
    address        VARCHAR(300) NOT NULL,
    phone          VARCHAR(20)  NOT NULL,
    contact_person VARCHAR(150) NOT NULL,
    location       VARCHAR(20)  NOT NULL
                   CHECK (location IN ('Україна','інша країна'))
);

CREATE TABLE IF NOT EXISTS deliveries (
    delivery_id   SERIAL PRIMARY KEY,
    delivery_date DATE    NOT NULL,
    medicine_id   INTEGER NOT NULL
                  REFERENCES medicines(medicine_id) ON DELETE RESTRICT,
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    supplier_id   INTEGER NOT NULL
                  REFERENCES suppliers(supplier_id) ON DELETE RESTRICT
);
"""

SUPPLIERS = [
    ("Фармація Україна ТОВ",        "м. Київ, вул. Хрещатик, 22",      "+38(044)123-45-67", "Іваненко Олена",  "Україна"),
    ("Здоров'я Плюс",               "м. Харків, просп. Науки, 14",     "+38(057)987-65-43", "Петренко Микола", "Україна"),
    ("БіоФарм",                     "м. Львів, вул. Франка, 5",        "+38(032)321-11-22", "Ковальчук Ірина", "Україна"),
    ("EuroPharma GmbH",             "Berlin, Unter den Linden, 10",    "+49(30)555-77-88",  "Hans Müller",     "інша країна"),
    ("MedSupply Poland Sp. z o.o.", "Warszawa, ul. Marszałkowska, 1",  "+48(22)999-00-11",  "Anna Kowalska",   "інша країна"),
]

MEDICINES = [
    ("UA/12345/01", "Ібупрофен 200мг",       "2024-01-10", 730,  "протизапальне",  45.50, False),
    ("UA/12345/02", "Диклофенак 50мг",       "2024-02-15", 1095, "протизапальне",  62.00, True),
    ("UA/12345/03", "Кетопрофен 100мг",      "2023-11-20", 1095, "протизапальне",  89.90, True),
    ("UA/12345/04", "Парацетамол 500мг",     "2024-03-05", 730,  "знеболююче",     28.75, False),
    ("UA/12345/05", "Анальгін 500мг",        "2024-01-25", 730,  "знеболююче",     18.00, False),
    ("UA/12345/06", "Кеторолак 10мг",        "2024-04-01", 730,  "знеболююче",     95.50, True),
    ("UA/12345/07", "Трамадол 50мг",         "2024-02-28", 730,  "знеболююче",    120.00, True),
    ("UA/12345/08", "Вітамін C 1000мг",      "2024-05-10", 1095, "вітаміни",       55.00, False),
    ("UA/12345/09", "Вітамін D3 2000МО",     "2024-04-20", 730,  "вітаміни",       89.00, False),
    ("UA/12345/10", "Мультивітамін Centrum", "2024-03-15", 365,  "вітаміни",      148.00, False),
    ("UA/12345/11", "Омега-3 1000мг",        "2024-06-01", 730,  "вітаміни",      210.00, False),
    ("UA/12345/12", "Мелоксикам 15мг",       "2023-12-10", 1825, "протизапальне",  78.50, True),
    ("UA/12345/13", "Дексаметазон 0.5мг",    "2024-01-30", 1825, "протизапальне", 112.00, True),
]

DELIVERIES = [
    ("2024-06-01",  1, 200, 1),
    ("2024-06-03",  2, 150, 2),
    ("2024-06-05",  4, 300, 1),
    ("2024-06-07",  8, 250, 3),
    ("2024-06-10",  5, 180, 2),
    ("2024-06-12",  9, 120, 4),
    ("2024-06-14",  3, 100, 5),
    ("2024-06-16", 10,  80, 4),
    ("2024-06-18",  6,  90, 5),
    ("2024-06-20", 11,  60, 3),
    ("2024-06-22", 12, 140, 1),
]

def create_tables(conn):
    with conn.cursor() as cur:
        cur.execute(DDL)
    conn.commit()
    print("✔ Таблиці створено.")

def insert_suppliers(conn):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM deliveries;")
        cur.execute("DELETE FROM medicines;")
        cur.execute("DELETE FROM suppliers;")
        cur.execute("ALTER SEQUENCE suppliers_supplier_id_seq RESTART WITH 1;")
        cur.executemany(
            """INSERT INTO suppliers (name, address, phone, contact_person, location)
               VALUES (%s, %s, %s, %s, %s)""", SUPPLIERS)
    conn.commit()
    print(f"✔ Вставлено {len(SUPPLIERS)} постачальників.")

def insert_medicines(conn):
    with conn.cursor() as cur:
        cur.execute("ALTER SEQUENCE medicines_medicine_id_seq RESTART WITH 1;")
        cur.executemany(
            """INSERT INTO medicines
               (reg_number, name, manufacture_date, shelf_life_days, med_group, price, prescription)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""", MEDICINES)
    conn.commit()
    print(f"✔ Вставлено {len(MEDICINES)} ліків.")

def insert_deliveries(conn):
    with conn.cursor() as cur:
        cur.execute("ALTER SEQUENCE deliveries_delivery_id_seq RESTART WITH 1;")
        cur.executemany(
            """INSERT INTO deliveries (delivery_date, medicine_id, quantity, supplier_id)
               VALUES (%s, %s, %s, %s)""", DELIVERIES)
    conn.commit()
    print(f"✔ Вставлено {len(DELIVERIES)} поставок.")

def main():
    print("=== Ініціалізація БД «Аптека» ===\n")
    conn = get_connection()
    try:
        create_tables(conn)
        insert_suppliers(conn)
        insert_medicines(conn)
        insert_deliveries(conn)
        print("\nБД успішно ініціалізовано!")
    finally:
        conn.close()

if __name__ == "__main__":
    main()