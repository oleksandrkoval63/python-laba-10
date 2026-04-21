import os
import random
from datetime import date, timedelta
from pathlib import Path

import psycopg2
from faker import Faker
from dotenv import load_dotenv

fake = Faker("uk_UA")

BRANDS = ["fiesta", "focus", "fusion", "mondeo"]
REPAIR_TYPES = ["гарантійний", "плановий", "капітальний"]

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


def run_sql_file(cur, path: Path):
    sql = path.read_text(encoding="utf-8")
    cur.execute(sql)


def seed(cur):
    # 6 clients
    for _ in range(6):
        cur.execute(
            """
            INSERT INTO clients(company_name, bank_account, phone, contact_person, address)
            VALUES (%s,%s,%s,%s,%s)
            """,
            (
                fake.company(),
                fake.iban(),
                fake.phone_number(),
                fake.name(),
                fake.address().replace("\n", ", "),
            ),
        )

    # cars: зробимо 8-12 машин, але марки з 4 варіантів
    cur.execute("SELECT client_id FROM clients ORDER BY client_id")
    client_ids = [r[0] for r in cur.fetchall()]

    cars_to_create = random.randint(8, 12)
    for _ in range(cars_to_create):
        cur.execute(
            """
            INSERT INTO cars(brand, new_price, client_id)
            VALUES (%s,%s,%s)
            """,
            (
                random.choice(BRANDS),
                round(random.uniform(450000, 1400000), 2),
                random.choice(client_ids),
            ),
        )

    # 15 repairs
    cur.execute("SELECT car_id FROM cars ORDER BY car_id")
    car_ids = [r[0] for r in cur.fetchall()]

    for _ in range(15):
        start = date.today() - timedelta(days=random.randint(1, 400))
        cur.execute(
            """
            INSERT INTO repairs(start_date, car_id, repair_type, hourly_rate_uah, discount_pct, hours_needed)
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            (
                start,
                random.choice(car_ids),
                random.choice(REPAIR_TYPES),
                round(random.uniform(350, 1200), 2),
                random.randint(0, 10),
                random.randint(1, 40),
            ),
        )


def main():
    conn = get_conn()
    conn.autocommit = True
    with conn.cursor() as cur:
        run_sql_file(cur, SQL_DIR / "01_schema.sql")
        seed(cur)
    conn.close()
    print("Ok: DB schema created and seeded")


if __name__ == "__main__":
    main()