import pytest


def test_create_transaction_success(test_client, currency_factory, expense_purpose_factory):
    response = test_client.post(
        "/transaction",
        json={
            "currency_id": currency_factory[0],
            "amount": 100.0,
            "expense_purpose_id": expense_purpose_factory("TEST")[0],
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
                "currency_id": 1,
                "amount": 0.0,
                "expense_purpose_id": 1,
                "user_telegram_id": 123456789,
            },
            400,
            "Amount cannot be zero",
        ),
        (
            {
                "currency_id": 1,
                "expense_purpose_id": 1,
                "user_telegram_id": 123456789
            },
            400,
            "missing required fields: amount",
        ),
    ],
)
def test_create_transaction_negative(
    test_client, invalid_data, expected_status_code, expected_error, currency_factory
):
    _ = currency_factory
    response = test_client.post("/transaction", json=invalid_data)
    assert response.status_code == expected_status_code
    assert expected_error.lower() in response.json["error"].lower()
