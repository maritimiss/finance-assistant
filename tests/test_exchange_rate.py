from exchange_rate import exchange_rate


def test_exchange_rates__success(monkeypatch):
    mock_resp = {
        "base_code": "USD",
        "conversion_rates": {
            "EUR": 0.9460,
            "RUB": 89.4817,
            "BYN": 3.4234,
        },
    }

    def mock_get_exchange_rates(url):
        return mock_resp

    monkeypatch.setattr("exchange_rate.get_exchange_rate", mock_get_exchange_rates)
    res = exchange_rate()
    del res["date"]
    assert res == mock_resp
