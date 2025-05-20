FROM python:3.12-slim

WORKDIR /app

COPY ./api ./api
COPY ./tests ./tests
COPY db_config.py .
COPY ./migrations ./migrations
COPY db.py .

ENV PYTHONPATH=/app

RUN pip install --no-cache-dir -r ./api/requirements.txt
RUN pip install --no-cache-dir pytest

CMD ["pytest"]