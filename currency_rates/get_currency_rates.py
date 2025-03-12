import os
import logging
from datetime import datetime
import requests
from apscheduler.schedulers.blocking import BlockingScheduler

CURRENCY_RATES = ["RUB", "BYN", "EUR"]
API_URL = "https://v6.exchangerate-api.com/v6/"
API_TOKEN = os.environ['API_TOKEN']
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def get_exchange_rate(url):
    resp = requests.get(url)
    return resp.json()


def exchange_rate():
    url = f"{API_URL}{API_TOKEN}/latest/USD"
    try:
        exchange_rates = get_exchange_rate(url)
    except Exception:
        raise ValueError("exchange rates error")

    if not exchange_rates:
        raise ValueError("exchange rates is empty")

    api_conversion_rates = exchange_rates["conversion_rates"]
    base = exchange_rates["base_code"]
    conversion_rates = {}

    for quote in CURRENCY_RATES:
        conversion_rates[quote] = api_conversion_rates[quote]

    currency_dict = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "base_code": base,
        "conversion_rates": conversion_rates
    }
    logging.getLogger(__name__).info(currency_dict)
    return currency_dict


if __name__ == '__main__':
    exchange_rate()
    scheduler = BlockingScheduler()
    scheduler.add_job(exchange_rate, 'interval', hours=1)
    scheduler.start()
