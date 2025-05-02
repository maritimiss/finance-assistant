from flask import Flask, jsonify

from db import DB
from db_config import DB_URL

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


@app.route("/get_purposes")
def list_purposes_json():
    data = get_purposes()
    return jsonify({"data:": data}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
