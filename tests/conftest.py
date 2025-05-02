import psycopg2
import pytest
import time

import requests

from db_config import TEST_DB_URL
from migrations.run_migrations import write_all_migrations

TABLES = ["expense_purposes", "currency", "user_transaction", "exchange_rate"]


def clean_tables():
    with psycopg2.connect(TEST_DB_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE;")

            cursor.execute("SELECT table_name FROM last_migration")


@pytest.fixture(autouse=True)
def measure_test_time():
    write_all_migrations(TEST_DB_URL)
    count = 1
    start = time.time()
    yield
    duration = time.time() - start
    print(f"\n Тест №{count} занял {duration:.2f} сек")
    count += 1


@pytest.fixture(scope="session", autouse=True)
def measure_session_time():
    start = time.time()
    yield
    duration = time.time() - start
    print(f"\n Вся тестовая сессия заняла {duration:.2f} сек")


@pytest.fixture(scope="module", autouse=True)
def measure_session_module_time():
    start = time.time()
    yield
    duration = time.time() - start
    print(f"\n Вся тестовая сессия на модуль заняла {duration:.2f} сек")
