FROM python:3.12-slim

WORKDIR /app

COPY ./db.py ./db.py
COPY ./db_config.py ./db_config.py
COPY ./migrations ./migrations
COPY migrations/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

ENV PYTHONPATH=/app

CMD ["python", "migrations/run_migrations.py"]