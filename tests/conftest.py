import psycopg2
import pytest
import time

from api.main import app
from db_config import DB_URL
from migrations.run_migrations import run_migrations as migrate
from db import DB
from pathlib import Path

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
        ids = []
        with psycopg2.connect(DB_URL) as conn:
            with conn.cursor() as cursor:
                for purpose in purposes:
                    cursor.execute(
                        "INSERT INTO expense_purposes (purpose) VALUES (%s) RETURNING id;",
                        (purpose,),
                    )
                    ids.append(cursor.fetchone()[0])
                conn.commit()
            return ids

    return _insert


@pytest.fixture
def db_session():
    from your_app import db

    yield db.session
    db.session.rollback()


@pytest.fixture()
def currency_factory():
    def _insert(*currencies):
        ids = []
        with psycopg2.connect(DB_URL) as conn:
            with conn.cursor() as cursor:
                for name, code, symbol in currencies:
                    cursor.execute(
                        "INSERT INTO currency (name, code, symbol) VALUES (%s, %s, %s) RETURNING id;",
                        (name, code, symbol),
                    )
                    ids.append(cursor.fetchone()[0])
                conn.commit()
            return ids

    return _insert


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
