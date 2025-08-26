import os.path
import builtins


def test_get_currency_data_success(test_client):
    code = "USD"
    response = test_client.get(f"/get_currency_data/{code}")

    assert response.status_code == 200
    data = response.get_json()
    assert "name" in data
    assert "symbol" in data


def test_get_currency_data_not_found(test_client):
    code = "XYZ"
    response = test_client.get(f"/get_currency_data/{code}")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Currency not found"


def test_get_currency_data_invalid_json(monkeypatch, test_client):
    def mock_open(*args, **kwargs):
        from io import StringIO

        return StringIO("{ invalid json")

    monkeypatch.setattr("builtins.open", mock_open)

    response = test_client.get("/get_currency_data/USD")
    assert response.status_code == 500
    assert response.get_json()["error"] == "currency.json corrupted"


def test_get_currency_data_file_not_found(monkeypatch, test_client):
    def mock_open_for_currency_file(file, *args, **kwargs):
        if os.path.basename(file) == "currency.json":
            raise FileNotFoundError("Simulated currency.json not found")
        return builtins.open(file, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", mock_open_for_currency_file)

    response = test_client.get("/get_currency_data/USD")
    assert response.status_code == 500
    assert response.get_json()["error"] == "currency.json not found"
