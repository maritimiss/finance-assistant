import psycopg2
import pytest
import time


from api.main import app
from db_config import DB_URL
from migrations.run_migrations import run_migrations as migrate
from db import DB
from pathlib import Path
from datetime import datetime


TABLES = ["expense_purposes", "currency", "user_transaction", "exchange_rate"]


@pytest.fixture
def db_cursor():
    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            yield cursor
            conn.commit()


@pytest.fixture(autouse=True)
def clean_tables():
    try:
        with psycopg2.connect(DB_URL) as conn:
            with conn.cursor() as cursor:
                for table_name in TABLES:
                    cursor.execute(f"TRUNCATE TABLE {table_name} CASCADE;")
    except Exception as e:
        print("Произошла ошибка очистки таблицы:", e)


@pytest.fixture()
def expense_purpose_factory():
    def _insert(*purposes):
        ids = []
        with psycopg2.connect(DB_URL) as conn:
            with conn.cursor() as cursor:
                for purpose in purposes:
                    cursor.execute(
                        "INSERT INTO expense_purposes (purpose) VALUES (%s) RETURNING id;",
                        (purpose,),
                    )
                    conn.commit()
                    id_ = cursor.fetchone()
                    ids.append(id_[0])
        return ids

    return _insert


@pytest.fixture()
def transaction_factory():
    def create_transaction(
        currency_id=1,
        amount=100,
        notes="notes",
        expense_purpose_id=1,
        user_telegram_id=12345,
    ):
        insert_data = """
                INSERT INTO user_transaction(currency_id, amount, created_at, notes, expense_purpose_id, user_telegram_id)
                VALUES (%s, %s, %s, %s, %s,%s) RETURNING id
                """
        with psycopg2.connect(DB_URL) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO currency(id, name, code, symbol)
                    VALUES (1, 'Рубль', 'RUB', '₽')
                    ON CONFLICT (id) DO NOTHING;
                    """
                )
                cursor.execute(
                    """
                    INSERT INTO expense_purposes (id, purpose)
                    VALUES (1, 'продукты')
                    ON CONFLICT (id) DO NOTHING;
                    """
                )
                cursor.execute(
                    insert_data,
                    (
                        currency_id,
                        amount,
                        datetime.now(),
                        notes,
                        expense_purpose_id,
                        user_telegram_id,
                    ),
                )
                conn.commit()

    return create_transaction()

@pytest.fixture()
def currency_factory():
    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("""INSERT INTO currency(name, code, symbol)
                              VALUES('ЕВРО', 'EUR', '€'),('РУБЛЬ', 'RUB', 'P'),('Белорусский рубль', 'BYN', 'B') RETURNING id;""")
            ids = [row[0] for row in cursor.fetchall()]
        conn.commit()
    return ids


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
    def create_transaction(purpose_ids, currency_id):
        insert_query = """
            INSERT INTO user_transaction 
            (currency_id, amount, created_at, notes, expense_purpose_id, user_telegram_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        db_cursor.execute(
            insert_query, (currency_id, 100.0, datetime.now(), "income", purpose_ids[0], 12345)
        )
        db_cursor.execute(
            insert_query, (currency_id, -10.0, datetime.now(), "expense", purpose_ids[1], 12345)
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
