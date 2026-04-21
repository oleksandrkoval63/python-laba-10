import os
from pathlib import Path

import psycopg2
from tabulate import tabulate
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
SQL_DIR = BASE_DIR / "sql"


def get_conn():
    load_dotenv(BASE_DIR / ".env")
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )


def print_table(cur, table_name: str, limit: int = 50):
    print(f"\n=== TABLE: {table_name} (STRUCTURE) ===")
    cur.execute(
        """
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_schema='public' AND table_name=%s
        ORDER BY ordinal_position
        """,
        (table_name,),
    )
    print(tabulate(cur.fetchall(), headers=["column", "type", "nullable"], tablefmt="grid"))

    print(f"\n=== TABLE: {table_name} (DATA, limit {limit}) ===")
    cur.execute(f"SELECT * FROM {table_name} ORDER BY 1 LIMIT %s", (limit,))
    rows = cur.fetchall()
    headers = [d.name for d in cur.description]
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def load_queries_text():
    return (SQL_DIR / "02_queries.sql").read_text(encoding="utf-8")


def run_query(cur, title: str, sql: str, params=None):
    print(f"\n=== {title} ===")
    cur.execute(sql, params or {})
    rows = cur.fetchall()
    headers = [d.name for d in cur.description]
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def main():
    conn = get_conn()
    with conn.cursor() as cur:
        print_table(cur, "clients")
        print_table(cur, "cars")
        print_table(cur, "repairs")

        q = load_queries_text()

        # Витягнемо частинами (простий спосіб: руками дублюємо SQL в коді)
        run_query(cur, "Q1 Warranty repairs", """
            SELECT r.repair_id, r.start_date, c.company_name, ca.brand, r.repair_type,
                   r.hourly_rate_uah, r.discount_pct, r.hours_needed
            FROM repairs r
            JOIN cars ca ON ca.car_id = r.car_id
            JOIN clients c ON c.client_id = ca.client_id
            WHERE r.repair_type = 'гарантійний'
            ORDER BY c.company_name ASC;
        """)

        run_query(cur, "Q2 Cost and cost with discount", """
            SELECT ca.car_id, c.company_name, ca.brand,
                   (r.hourly_rate_uah * r.hours_needed) AS cost_uah,
                   (r.hourly_rate_uah * r.hours_needed) * (1 - r.discount_pct/100.0) AS cost_with_discount_uah
            FROM repairs r
            JOIN cars ca ON ca.car_id = r.car_id
            JOIN clients c ON c.client_id = ca.client_id
            ORDER BY ca.car_id, r.repair_id;
        """)

        brand = "focus"  # параметр (можеш змінити на fiesta/fusion/mondeo)
        run_query(cur, f"Q3 Repairs by brand = {brand}", """
            SELECT r.repair_id, r.start_date, ca.brand, c.company_name, r.repair_type, r.hours_needed
            FROM repairs r
            JOIN cars ca ON ca.car_id = r.car_id
            JOIN clients c ON c.client_id = ca.client_id
            WHERE ca.brand = %(brand)s
            ORDER BY r.start_date DESC;
        """, {"brand": brand})

        run_query(cur, "Q4 Total paid by each client", """
            SELECT c.company_name,
                   SUM((r.hourly_rate_uah * r.hours_needed) * (1 - r.discount_pct/100.0)) AS total_paid_uah
            FROM repairs r
            JOIN cars ca ON ca.car_id = r.car_id
            JOIN clients c ON c.client_id = ca.client_id
            GROUP BY c.company_name
            ORDER BY c.company_name;
        """)

        run_query(cur, "Q5 Repairs type count by client (crosstab-like)", """
            SELECT c.company_name,
                   COUNT(*) FILTER (WHERE r.repair_type='гарантійний') AS warranty_cnt,
                   COUNT(*) FILTER (WHERE r.repair_type='плановий')   AS planned_cnt,
                   COUNT(*) FILTER (WHERE r.repair_type='капітальний') AS capital_cnt
            FROM repairs r
            JOIN cars ca ON ca.car_id = r.car_id
            JOIN clients c ON c.client_id = ca.client_id
            GROUP BY c.company_name
            ORDER BY c.company_name;
        """)

        run_query(cur, "Q6 Repairs count by brand", """
            SELECT ca.brand, COUNT(*) AS repairs_cnt
            FROM repairs r
            JOIN cars ca ON ca.car_id = r.car_id
            GROUP BY ca.brand
            ORDER BY ca.brand;
        """)

    conn.close()
    print("\nOk: printed tables and queries")


if __name__ == "__main__":
    main()