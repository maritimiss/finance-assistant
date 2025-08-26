FROM python:3.12-slim

WORKDIR /app

COPY main.py .
COPY db.py .
COPY config.py .
COPY requirements.txt .
COPY currency.json .

RUN pip install --no-cache-dir -r requirements.txt

ENV PYTHONPATH=/app

CMD ["python", "main.py"]