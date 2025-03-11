FROM python:3.12-slim

WORKDIR /app

COPY requiremets.txt .

RUN pip install --no-cache-dir -r requiremets.txt

COPY . .

CMD ["python", "main_finance_bot.py"]