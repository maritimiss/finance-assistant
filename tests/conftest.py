import psycopg2
import pytest
import time

from api.main import app
from db_config import DB_URL
from migrations.run_migrations import write_all_migrations

TABLES = ["expense_purposes", "currency", "user_transaction", "exchange_rate"]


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
        with psycopg2.connect(DB_URL) as conn:
            with conn.cursor() as cursor:
                for purpose in purposes:
                    cursor.execute(
                        "INSERT INTO expense_purposes (purpose) VALUES (%s);",
                        (purpose,),
                    )

    return _insert


@pytest.fixture()
def currency_factory():
    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("""INSERT INTO currency(name, code, symbol, rate)
                              VALUES('ЕВРО', 'EUR', '€', 0.93),('РУБЛЬ', 'RUB', 'P', 1.0),('Белорусский рубль', 'BYN', 'B', 2.0);""")
        conn.commit()


@pytest.fixture(autouse=True)
def measure_test_time():
    start = time.time()
    yield
    duration = time.time() - start
    print(f"\n Один тест занял {duration:.2f} сек")


@pytest.fixture(scope="session", autouse=True)
def run_migrations():
    start = time.time()
    try:
        write_all_migrations(DB_URL)
    except Exception as e:
        print("Произошла ошибка наката таблиц миграции", e)
    yield
    duration = time.time() - start
    print(f"\n Вся тестовая сессия заняла {duration:.2f} сек")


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
