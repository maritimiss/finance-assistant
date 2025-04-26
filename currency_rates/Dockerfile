FROM python:3.12-slim
RUN apt update -y && apt upgrade -y

WORKDIR /app
RUN mkdir rates

COPY currency_rates/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY currency_rates/get_currency_rates.py ./rates
COPY ../db.py .
COPY ../db_config.py .
COPY common/ ./common/

ENV PYTHONPATH=.

CMD ["python", "rates/get_currency_rates.py"]