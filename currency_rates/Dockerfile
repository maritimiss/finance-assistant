FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY get_currency_rates.py .

CMD ["python", "get_currency_rates.py"]