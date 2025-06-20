def test_create_transaction_negative(
    test_client, clean_tables, currency_factory, expense_purpose_factory
):
    currency_ids = currency_factory(("USD", "USD", "$"))
    valid_currency_id = currency_ids[0]

    purpose_ids = expense_purpose_factory("Food")
    valid_purpose_id = purpose_ids[0]

    invalid_data = {
        "currency_id": valid_currency_id,
        "amount": 100.0,
        "expense_purpose_id": 99999,
        "user_telegram_id": 123456789,
    }
    response = test_client.post("/transaction", json=invalid_data)
    assert response.status_code == 400
    assert "неверный expense_purpose_id" in response.get_json()["ошибка"]

    invalid_data = {
        "currency_id": valid_currency_id,
        "amount": -100.0,
        "expense_purpose_id": valid_purpose_id,
        "user_telegram_id": 123456789,
    }
    response = test_client.post("/transaction", json=invalid_data)
    assert response.status_code == 400
    assert response.get_json()["ok"] is False

    invalid_data = {
        "currency_id": valid_currency_id,
        "expense_purpose_id": valid_purpose_id,
        "user_telegram_id": 123456789,
    }
    response = test_client.post("/transaction", json=invalid_data)
    assert response.status_code == 400
    assert response.get_json()["ok"] is False
    assert "amount" in response.get_json()["ошибка"].lower()
