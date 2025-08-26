import psycopg2
import pytest
import time


from api.main import app
from db_config import DB_URL
from datetime import datetime
from migrations.run_migrations import run_migrations as migrate
from db import DB
from pathlib import Path

TABLES = ["expense_purposes", "currency", "user_transaction", "exchange_rate"]


@pytest.fixture
def db_cursor():
    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            yield cursor
            conn.commit()


@pytest.fixture(autouse=True)
def clean_tables(db_cursor):
    try:
        for table_name in TABLES:
            db_cursor.execute(f"TRUNCATE TABLE {table_name} CASCADE;")
    except Exception as e:
        print("Произошла ошибка очистки таблицы:", e)


@pytest.fixture
def expense_purpose_factory(db_cursor):
    def _insert(*purposes):
        ids = []
        for purpose in purposes:
            db_cursor.execute(
                "INSERT INTO expense_purposes (purpose) VALUES (%s) RETURNING id;",
                (purpose,),
            )
            inserted_id = db_cursor.fetchone()[0]
            ids.append(inserted_id)
        return ids

    return _insert


@pytest.fixture(autouse=True)
def currency_factory(db_cursor):
    db_cursor.execute("""INSERT INTO currency(id, name, code, symbol)
                        VALUES(1, 'ЕВРО', 'EUR', '€'),(2, 'РУБЛЬ', 'RUB', 'P'),(3, 'Белорусский рубль', 'BYN', 'B');""")


@pytest.fixture(autouse=True)
def measure_test_time():
    start = time.time()
    yield
    duration = time.time() - start
    print(f"\n Один тест занял {duration:.2f} сек")


@pytest.fixture(scope="session", autouse=True)
def run_migrations():
    db_client = DB(DB_URL)
    migr_dir = Path(__file__).parent.parent / "migrations"
    start = time.time()
    try:
        migrate(db_client, migr_dir)
    except Exception as e:
        print("Произошла ошибка наката таблиц миграции", e)
    yield
    duration = time.time() - start
    print(f"\n Вся тестовая сессия заняла {duration:.2f} сек")


@pytest.fixture
def transaction_factory(db_cursor):
    def create_transaction(purpose_ids):
        insert_query = """
            INSERT INTO user_transaction 
            (currency_id, amount, created_at, notes, expense_purpose_id, user_telegram_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        db_cursor.execute(
            insert_query, (1, 100.0, datetime.now(), "income", purpose_ids[0], 12345)
        )
        db_cursor.execute(
            insert_query, (1, -10.0, datetime.now(), "expense", purpose_ids[1], 12345)
        )
        db_cursor.connection.commit()

    return create_transaction


@pytest.fixture(scope="module", autouse=True)
def measure_session_module_time():
    start = time.time()
    yield
    duration = time.time() - start
    print(f"\n Вся тестовая сессия на модуль заняла {duration:.2f} сек")


@pytest.fixture(scope="session")
def test_client():
    with app.test_client() as client:
        yield client
