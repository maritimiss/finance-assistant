import os

from bot.api_clients import FinanceApiClient

TOKEN = os.environ['BOT_TOKEN']
FINANCE_API_URL = FinanceApiClient("http://127.0.0.1:5000")