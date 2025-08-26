import requests
from requests import HTTPError


class PurposeAlreadyExistsError(Exception):
    pass


class InvalidCurrencyCode(Exception):
    pass


class FinanceApiClient:
    def __init__(self, url: str):
        self.url = url

    def ping(self):
        response = requests.get(self.url + "/ping")
        response.raise_for_status()
        data = response.json()
        return data

    def list_purposes(self):
        response = requests.get(self.url + "/list_purposes")
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            raise HTTPError(
                "Ошибка получения списка статей расходов. Попробуйте еще раз.",
                response=response,
            )

    def get_rates(self):
        response = requests.get(self.url + "/get_rates")
        response.raise_for_status()
        data = response.json()
        return data

    def add_purpose(self, purpose: str):
        response = requests.post(
            self.url + "/add_purpose", json={"purpose_name": purpose}
        )
        response.raise_for_status()
        data = response.json()
        return data

    def add_new_expense_purpose(self, name: str):
        response = requests.post(self.url + "/add_purpose", json={"purpose_name": name})
        if response.status_code == 200:
            return
        elif response.status_code == 403:
            raise PurposeAlreadyExistsError(f"Такая статья расходов {name} уже есть")
        elif response.status_code == 422:
            raise ValueError("Ошибка нет данных")
        else:
            response.raise_for_status()

    def validate_currency_code(self, code: str) -> dict[str, str]:
        response = requests.get(f"{self.url}/get_currency_data/{code}")
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise InvalidCurrencyCode(f"Валюта {code} не найдена")
        else:
            response.raise_for_status()
