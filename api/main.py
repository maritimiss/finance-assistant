from decimal import Decimal
from flask import request, Flask, jsonify
from datetime import datetime

from db import DB
from config import DB_URL
import os
import json

app = Flask("finance_assistant_api")
CURRENCY_FILE_PATH = os.path.join(os.path.dirname(__file__), "currency.json")

db_client = DB(DB_URL)


def get_purposes() -> list:
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT purpose FROM expense_purposes")
            purposes = cursor.fetchall()
            return list({purpose[0] for purpose in purposes})


@app.route("/ping")
def ping():
    return jsonify({"ok": True})


def validate_transaction_details(data):
    required_fields = [
        "currency_id",
        "amount",
        "expense_purpose_id",
        "user_telegram_id",
    ]
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return f"Missing required fields: {', '.join(missing_fields)}", False
    try:
        amount = Decimal(str(data["amount"]))
    except (ValueError, TypeError):
        return "Amount must be number", False
    if amount == Decimal("0"):
        return "Amount cannot be zero", False

    return None, True


@app.route("/transaction", methods=["POST"])
def create_new_transaction():
    try:
        data = request.json
        currency_id = data.get("currency_id", 1)
        error, is_valid = validate_transaction_details(data)
        if not is_valid:
            return jsonify({"ok": False, "error": error}), 400

        with db_client.connection:
            with db_client.connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                if not cursor.fetchone():
                    return jsonify({"ok": False, "error": "DB connection failed"}), 400
                cursor.execute(
                    """INSERT INTO user_transaction
                (currency_id, amount, created_at, expense_purpose_id, user_telegram_id, notes)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                    (
                        currency_id,
                        Decimal(str(data["amount"])),
                        data.get("created_at"),
                        data["expense_purpose_id"],
                        data["user_telegram_id"],
                        data.get("notes", ""),
                    ),
                )
        return jsonify({"ok": True}), 201

    except Exception:
        return jsonify({"ok": False, "error": "Transaction processing failed"}), 400


@app.route("/transaction", methods=["GET"])
def get_transaction():
    user_id = request.args.get("user_telegram_id")
    expense_purpose_id = request.args.get("expense_purpose_id")
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    sort = request.args.get("sort", "desc")
    transaction_type = request.args.get("transaction_type")

    valid_types = {None, "income", "expense"}
    if transaction_type not in valid_types:
        return jsonify({"error": "Invalid transaction type"}), 400

    def valid_date(s):
        try:
            datetime.fromisoformat(s)
            return True
        except Exception:
            return False

    if date_from and not valid_date(date_from):
        return jsonify({"error": "Invalid date_from format"}), 400
    if date_to and not valid_date(date_to):
        return jsonify({"error": "Invalid date_to format"}), 400
    if date_from and date_to:
        d_from = datetime.fromisoformat(date_from)
        d_to = datetime.fromisoformat(date_to)
        if d_to < d_from:
            return jsonify(
                {"error": "date_to must be great than or equal to date_from"}
            ), 400

    sort_order = "ASC" if sort.lower() == "asc" else "DESC"

    where = []
    params = []

    if transaction_type == "income":
        where.append("amount >= 0")
    elif transaction_type == "expense":
        where.append("amount < 0")
    if date_from:
        where.append("created_at >= %s")
        params.append(date_from)
    if date_to:
        where.append("created_at <= %s")
        params.append(date_to)
    if user_id:
        where.append("user_telegram_id = %s")
        params.append(user_id)
    if expense_purpose_id:
        where.append("expense_purpose_id = %s")
        params.append(expense_purpose_id)

    where_clause = f"WHERE {' AND '.join(where)}" if where else ""

    try:
        limit = int(request.args.get("limit", 20))
    except ValueError:
        return jsonify({"error": "limit must be integer"}), 400
    try:
        offset = int(request.args.get("offset", 0))
    except ValueError:
        return jsonify({"error": "offset must be integer"}), 400

    query = f"""
        SELECT 
            id,
            currency_id,
            amount,
            created_at,
            notes,
            expense_purpose_id,
            user_telegram_id
        FROM user_transaction
        {where_clause}
        ORDER BY created_at {sort_order}
        LIMIT %s OFFSET %s
    """
    params.append(limit)
    params.append(offset)

    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()
    transactions = [
        {
            "id": row[0],
            "currency_id": row[1],
            "amount": float(row[2]),
            "created_at": row[3].isoformat(),
            "notes": row[4],
            "expense_purpose_id": row[5],
            "user_telegram_id": row[6],
        }
        for row in rows
    ]
    return jsonify(transactions)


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


@app.route("/get_currency_data/<code>")
def get_currency_data(code):
    try:
        with open(CURRENCY_FILE_PATH, "r", encoding="utf-8") as f:
            currency_data = json.load(f)
    except FileNotFoundError:
        return jsonify({"error": "currency.json not found"}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "currency.json corrupted"}), 500

    data = currency_data.get(code.upper())
    if data:
        return jsonify(data), 200
    else:
        return jsonify({"error": "Currency not found"}), 404


@app.route("/budget_limits", methods=["POST"])
def set_budget_limit():
    data = request.json
    currency_id = data.get("currency_id")
    amount = data.get("amount")
    expense_purpose_id = data.get("expense_purpose_id")
    if not isinstance(currency_id, int):
        return jsonify(
            {
                "ok": False,
                "error": f"incorrect field 'currency_id'. An integer expected, got {currency_id}.",
            }
        ), 422
    if not isinstance(amount, (int, float)) or amount < 0:
        return jsonify(
            {
                "ok": False,
                "error": f"incorrect field 'amount'. A non-negative number expected, got {amount}.",
            }
        ), 422
    if not isinstance(expense_purpose_id, int):
        return jsonify(
            {
                "ok": False,
                "error": f"incorrect field 'expense_purpose_id'. An integer expected, got {expense_purpose_id}.",
            }
        ), 422
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM currency WHERE id = %s", (currency_id,))
            if cursor.fetchone() is None:
                return jsonify({"ok": False, "error": f"currency_id {currency_id} does not exist."}), 404
            cursor.execute("SELECT 1 FROM expense_purposes WHERE id = %s", (expense_purpose_id,))
            if cursor.fetchone() is None:
                return jsonify({"ok": False, "error": f"expense_purpose_id {expense_purpose_id} does not exist."}), 404
            cursor.execute(
                """INSERT INTO budget_limits (expense_purpose_id, amount, currency_id)
                VALUES (%s, %s, %s)
                ON CONFLICT (expense_purpose_id) DO UPDATE SET
                amount = EXCLUDED.amount,
                currency_id = EXCLUDED.currency_id,
                created_at = EXCLUDED.created_at
                """,
                (
                    expense_purpose_id,
                    amount,
                    currency_id
                ),
            )
            return jsonify({"ok": True}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
