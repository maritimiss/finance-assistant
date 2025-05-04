from api.main import app
import psycopg2
from db_config import TEST_DB_URL
import pytest

TABLES = ["expense_purposes", "currency", "user_transaction", "exchange_rate"]

@pytest.fixture(autouse=True)
def clean_tables():
    with psycopg2.connect(TEST_DB_URL) as conn:
        with conn.cursor() as cursor:
            for table_name in TABLES:
                cursor.execute(f"TRUNCATE TABLE {table_name} CASCADE;")
        conn.commit()



@pytest.fixture()
def expense_purpose_factory():
    with psycopg2.connect(TEST_DB_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO expense_purposes (purpose) VALUES ('Продукты'),('Кафе'); ")


@pytest.fixture(autouse=True)
def test_client():
    with app.test_client() as client:
        yield client
