from flask import request, Flask, jsonify
from db import DB
from .config import DB_URL

app = Flask("finance_assistant_api")

db_client = DB(DB_URL)

def get_purposes() -> list:
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT purpose FROM expense_purposes")
            purposes = cursor.fetchall()
            return list({purpose[0] for purpose in purposes})


@app.route("/ping")
def ping():
    return jsonify({"OK": True})


def validate_transaction_details(data):
    required_fields = ["currency_id", "amount", "expense_purpose_id", "user_telegram_id"]
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        raise ValueError(f"Обязательные поля отсутствуют: {', '.join(missing_fields)}",
                         {"missing_fields": missing_fields})

    try:
        amount = float(data["amount"])
        if amount <= 0:
            raise ValueError("Поле 'amount' должно быть положительным")
    except (ValueError, TypeError):
        raise ValueError("Поле 'amount' должно быть числом")

    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM currency Where id =%s", (data["currency_id"],))
            if not cursor.fetchone():
                raise ValueError("неверный currency_id")
            cursor.execute("SELECT 1 FROM expense_purposes WHERE id =%s", (data["expense_purpose_id"],))
            if not cursor.fetchone():
                raise ValueError("Неверный expense_purpose_id")


@app.route("/transaction", methods=["POST"])
def create_new_transaction():
    try:
        data = request.json
        validate_transaction_details(data)

        currency_id = data["currency_id"]
        amount = float(data["amount"])
        expense_purpose_id = data["expense_purpose_id"]
        user_telegram_id = data["user_telegram_id"]
        notes = data.get("notes")
        created_at = data.get("created_at")

        with db_client.connection:
            with db_client.connection.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO user_transaction
                    (currency_id, amount, created_at, notes, expense_purpose_id, user_telegram_id)
                    VALUES (%s, %s, %s, %s, %s, %s)""",
                    (
                        currency_id,
                        amount,
                        created_at,
                        notes,
                        expense_purpose_id,
                        user_telegram_id
                    )
                )
        return jsonify({"ok":True}), 201

    except ValueError as e:
        error_message = str(e.args[0]) if e.args else "Ошибка валидации"
        response = {"ok":False, "ошибка":error_message}
        if len(e.args) > 1 and isinstance(e.args[1], dict):
            response.update(e.args[1])
        return jsonify(response), 400


@app.route("/get_rates")
def get_rates():
    with db_client.connection as conn:
        with conn.cursor() as cursor:
            cursor.execute("""SELECT code, name, symbol
                            FROM currency""")
            res = cursor.fetchall()
            return jsonify({"rates": res})


@app.route("/add_purpose", methods=["POST"])
def add_purpose():
    data = request.json
    purpose_name = data.get("purpose_name")
    if not isinstance(purpose_name, str) or not purpose_name.strip():
        return jsonify(
            {
                "ok": False,
                "error": f"name {purpose_name} is not valid for a new purpose.",
            }
        ), 422
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            purpose_name = purpose_name.strip().lower()
            cursor.execute(
                "SELECT * FROM expense_purposes WHERE purpose = %s", (purpose_name,)
            )
            if cursor.fetchone():
                return jsonify(
                    {
                        "ok": False,
                        "error": f"purpose with name {purpose_name} already exists.",
                    }
                ), 403
            cursor.execute(
                "INSERT INTO expense_purposes (purpose) VALUES (%s)", (purpose_name,)
            )
            return jsonify({"ok": True}), 200


@app.route("/list_purposes")
def list_purposes_json():
    data = get_purposes()
    return jsonify({"data": data}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
