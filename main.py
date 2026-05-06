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

def print_table(title, rows, col_names):
    print(f"\n{title}")
    print("-" * 60)
    if not rows:
        print("  (немає даних)")
        return
    col_w = [len(c) for c in col_names]
    str_rows = []
    for row in rows:
        str_row = [str(v) if v is not None else "NULL" for v in row]
        str_rows.append(str_row)
        for i, val in enumerate(str_row):
            col_w[i] = max(col_w[i], len(val))
    header = "  ".join(f"{col_names[i]:<{col_w[i]}}" for i in range(len(col_names)))
    print(header)
    print("-" * 60)
    for str_row in str_rows:
        line = "  ".join(f"{str_row[i]:<{col_w[i]}}" for i in range(len(col_names)))
        print(line)
    print(f"\nРядків: {len(rows)}")

def show_all_tables(conn):
    with conn.cursor() as cur:
        cur.execute("""
            SELECT medicine_id, reg_number, name, manufacture_date,
                   shelf_life_days, med_group, price,
                   CASE WHEN prescription THEN 'так' ELSE 'ні' END
            FROM medicines ORDER BY medicine_id
        """)
        print_table("ТАБЛИЦЯ: medicines (Ліки)", cur.fetchall(),
            ["ID","Рег.номер","Назва","Дата вир.","Термін(дн)","Група","Ціна","За рецептом"])

        cur.execute("SELECT * FROM suppliers ORDER BY supplier_id")
        print_table("ТАБЛИЦЯ: suppliers (Постачальники)", cur.fetchall(),
            ["ID","Назва","Адреса","Телефон","Контактна особа","Розташування"])

        cur.execute("SELECT * FROM deliveries ORDER BY delivery_id")
        print_table("ТАБЛИЦЯ: deliveries (Поставки)", cur.fetchall(),
            ["ID","Дата","ID ліки","Кількість","ID постач."])

def main():
    print("Лабораторна робота №9 - Варіант 15: Аптека")
    print("=" * 60)

    conn = get_connection()
    try:
        show_all_tables(conn)

        # Запит 1
        with conn.cursor() as cur:
            cur.execute("""
                SELECT reg_number, name, med_group, price
                FROM medicines
                WHERE prescription = TRUE
                ORDER BY name
            """)
            print_table("ЗАПИТ 1: Ліки за рецептом",
                cur.fetchall(), ["Рег.номер","Назва","Група","Ціна"])

        # Запит 2
        for group in ['вітаміни','знеболююче','протизапальне']:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT reg_number, name, price,
                           CASE WHEN prescription THEN 'так' ELSE 'ні' END
                    FROM medicines
                    WHERE med_group = %s
                    ORDER BY name
                """, (group,))
                print_table(f"ЗАПИТ 2: Ліки групи {group}",
                    cur.fetchall(), ["Рег.номер","Назва","Ціна","За рецептом"])

        # Запит 3
        with conn.cursor() as cur:
            cur.execute("""
                SELECT d.delivery_id, d.delivery_date, m.name,
                       d.quantity, m.price,
                       (d.quantity * m.price)::NUMERIC(12,2) AS total_cost
                FROM deliveries d
                JOIN medicines m ON m.medicine_id = d.medicine_id
                ORDER BY d.delivery_id
            """)
            print_table("ЗАПИТ 3: Вартість кожної поставки",
                cur.fetchall(), ["ID","Дата","Ліки","Кількість","Ціна","Сума(грн)"])

        # Запит 4
        with conn.cursor() as cur:
            cur.execute("""
                SELECT s.name, s.location,
                       COUNT(d.delivery_id) AS deliveries_count,
                       SUM(d.quantity * m.price)::NUMERIC(12,2) AS total_paid
                FROM deliveries d
                JOIN suppliers s ON s.supplier_id = d.supplier_id
                JOIN medicines m ON m.medicine_id = d.medicine_id
                GROUP BY s.supplier_id, s.name, s.location
                ORDER BY total_paid DESC
            """)
            print_table("ЗАПИТ 4: Загальна сума по постачальниках",
                cur.fetchall(), ["Постачальник","Розташування","Поставок","Сума(грн)"])

        # Запит 5
        with conn.cursor() as cur:
            cur.execute("""
                SELECT m.med_group,
                       COUNT(*) FILTER (WHERE s.location = 'Україна') AS ukraine,
                       COUNT(*) FILTER (WHERE s.location = 'інша країна') AS foreign_country,
                       COUNT(*) AS total
                FROM deliveries d
                JOIN medicines m ON m.medicine_id = d.medicine_id
                JOIN suppliers s ON s.supplier_id = d.supplier_id
                GROUP BY m.med_group
                ORDER BY m.med_group
            """)
            print_table("ЗАПИТ 5: Перехресний",
                cur.fetchall(), ["Група","Україна","Інша країна","Всього"])

        # Запит 6
        with conn.cursor() as cur:
            cur.execute("""
                SELECT reg_number, name, manufacture_date, shelf_life_days,
                       (manufacture_date + shelf_life_days * INTERVAL '1 day')::DATE
                FROM medicines
                ORDER BY 5
            """)
            print_table("ЗАПИТ 6: Дата придатності",
                cur.fetchall(), ["Рег.номер","Назва","Дата вир.","Термін(дн)","Придатний до"])

    finally:
        conn.close()
        print("\nГотово.")

if __name__ == "__main__":
    main()