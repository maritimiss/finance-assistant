import pytest


@pytest.mark.parametrize(
    "params, expected_result",
    [
        ({"user_telegram_id": "12345", "transaction_type": "income"}, [100.0]),
        ({"user_telegram_id": "12345", "transaction_type": "expense"}, [-10.0]),
        ({"user_telegram_id": "12345"}, [100.0, -10.0]),
        ({"expense_purpose_id": "1"}, [100.0]),
        ({"expense_purpose_id": "2"}, [-10.0]),
    ],
)
def test_get_transaction(
    test_client, expense_purpose_factory, transaction_factory, currency_factory, params, expected_result
):
    ids = currency_factory
    purpose_ids = expense_purpose_factory("Salary", "Cost")
    transaction_factory(purpose_ids, ids[0])

    if "expense_purpose_id" in params:
        if params["expense_purpose_id"] == "1":
            params["expense_purpose_id"] = str(purpose_ids[0])
        elif params["expense_purpose_id"] == "2":
            params["expense_purpose_id"] = str(purpose_ids[1])

    response = test_client.get("/transaction", query_string=params)
    assert response.status_code == 200
    json_data = response.get_json()
    if not expected_result:
        assert json_data == []
    else:
        amounts = sorted(tx["amount"] for tx in json_data)
        assert amounts == sorted(expected_result)
