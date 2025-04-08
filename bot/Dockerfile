FROM python:3.12-slim
RUN apt update -y && apt upgrade -y
WORKDIR /app
RUN mkdir bot

COPY bot/requiremets.txt .

RUN pip install --no-cache-dir -r requiremets.txt

COPY bot/ ./bot/
COPY ../db.py .
COPY ../db_config.py .

ENV PYTHONPATH=.
CMD ["python", "bot/main_finance_bot.py"]