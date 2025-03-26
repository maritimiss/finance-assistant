import os
from datetime import datetime, timezone
import logging
import requests
import psycopg2
from psycopg2.extras import execute_values
from apscheduler.schedulers.blocking import BlockingScheduler

API_URL = "https://v6.exchangerate-api.com/v6"
API_TOKEN = os.environ['API_TOKEN']

pg_user = os.environ["POSTGRES_USER"]
pg_password = os.environ["POSTGRES_PASSWORD"]
pg_host = os.environ["POSTGRES_HOST"]
pg_port = os.environ["POSTGRES_PORT"]
pg_db_name = os.environ["POSTGRES_DB"]

DB_URL = f"postgresql://{pg_user}:{pg_password}@{pg_host}:{pg_port}/{pg_db_name}"
logging.basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=logging.DEBUG)


def get_currency_data():
    """Получает id и список кодов валют из БД."""
    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, code FROM currency")
            currency_data = cursor.fetchall()
            return {code: currency_id for currency_id, code in currency_data}


def get_exchange_rate():
    """Получает курсы валют по API."""
    url = f"{API_URL}/{API_TOKEN}/latest/USD"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return data.get("conversion_rates", {})
    except requests.exceptions.RequestException as e:
        logging.error(f"Ошибка при получении курсов валют: {e}")


def update_exchange_rates():
    """Обновляет таблицу exchange_rate актуальными данными по курсам."""
    currency_data = get_currency_data()
    exchange_rates = get_exchange_rate()
    actual_dt = datetime.now(timezone.utc)

    if not exchange_rates:
        logging.error("Ошибка: данные о курсах валют пустые.")
        return

    data_for_db_insertion = []

    for currency_code, currency_id in currency_data.items():
        rate = exchange_rates.get(currency_code)
        if rate is None:
            logging.warning(f"Предупреждение: нет данных по курсу для {currency_code}")
            continue
        data_for_db_insertion.append((currency_id, rate, actual_dt))

    if not data_for_db_insertion:
        logging.warning("Нет данных для вставки в БД.")
        return


    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            execute_values(cursor,
                           "INSERT INTO exchange_rate (currency_id, rate, actual_dt) VALUES %s",
                           data_for_db_insertion)
        logging.info("Курсы валют обновлены успешно.")


if __name__ == "__main__":
    scheduler = BlockingScheduler()
    scheduler.add_job(update_exchange_rates, 'interval', hours=1)
    update_exchange_rates()
    scheduler.start()
