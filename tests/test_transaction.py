from datetime import datetime


def test_create_transaction(test_client, transaction_factory):
    dataload = {
        "currency_id": 1,
        "amount": 100,
        "created_at": datetime.now().isoformat(),
        "expense_purpose_id": 1,
        "user_telegram_id": 12345,
    }
    response = test_client.post("/transaction", json=dataload)
    assert response.status_code == 201
    json_data = response.get_json()
    assert "ok" in json_data
