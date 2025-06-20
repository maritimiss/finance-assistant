import psycopg2

from config import DB_URL


def test_create_transaction_success(
    test_client, clean_tables, currency_factory, expense_purpose_factory
):
    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO currency (name, code, symbol) VALUES ('USD', 'USD', '$') RETURNING id;"
            )
            currency_id = cursor.fetchone()[0]
            conn.commit()

    purpose_ids = expense_purpose_factory("Food")
    expense_purpose_id = purpose_ids[0]

    data = {
        "currency_id": currency_id,
        "amount": 100.0,
        "expense_purpose_id": expense_purpose_id,
        "user_telegram_id": 123456789,
        "notes": "Test transaction",
    }

    response = test_client.post("/transaction", json=data)

    assert response.status_code == 201
    assert response.get_json()["ok"] is True

    with psycopg2.connect(DB_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM user_transaction WHERE amount = 100.0 AND currency_id = %s;",
                (currency_id,),
            )
            assert cursor.fetchone() is not None, "Транзакция не найдена в БД"
