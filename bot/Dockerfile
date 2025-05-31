FROM python:3.12-slim
RUN apt update -y && apt upgrade -y
WORKDIR /app
RUN mkdir bot

COPY bot/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY bot/ ./bot/
COPY ../db.py .
COPY ../db_config.py .
COPY common/ ./common/

ENV PYTHONPATH=.
CMD ["python", "bot/main_finance_bot.py"]