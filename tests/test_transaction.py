import pytest


def test_create_transaction_success(test_client):
    response = test_client.post(
        "/transaction",
        json={
            "currency_id": 1,
            "amount": 100.0,
            "expense_purpose_id": 1,
            "user_telegram_id": 123456789,
            "notes": "Test transaction",
        },
    )
    assert response.status_code == 201
    assert response.json["ok"] is True


@pytest.mark.parametrize(
    "invalid_data, expected_status_code, expected_error",
    [
        (
            {
                "currency_id": 99999,
                "amount": 100.0,
                "expense_purpose_id": 1,
                "user_telegram_id": 123456789,
            },
            400,
            "Amount must be number",
        ),
        (
            {
                "currency_id": 1,
                "amount": -100.0,
                "expense_purpose_id": 1,
                "user_telegram_id": 123456789,
            },
            400,
            "ok",
        ),
        (
            {"currency_id": 1, "expense_purpose_id": 1, "user_telegram_id": 123456789},
            400,
            "amount",
        ),
    ],
)
def test_create_transaction_negative(
    test_client, invalid_data, expected_status_code, expected_error
):
    response = test_client.post("/transaction", json=invalid_data)
    assert response.status_code == expected_status_code
    json_response = response.json

    if expected_error == "ok":
        assert json_response["ok"] is False
    else:
        assert expected_error.lower() in json_response["error"].lower()
