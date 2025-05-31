def test_get_rates(test_client, currency_factory):
    response = test_client.get("/get_rates")
    assert response.status_code == 200
    response_data = response.get_json()
    assert "rates" in response_data
    rates = response_data["rates"]
    assert isinstance(rates, list)
    assert len(rates) > 0
