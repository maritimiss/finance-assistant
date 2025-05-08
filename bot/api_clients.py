import requests
from requests import HTTPError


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
            raise HTTPError("Ошибка получения списка статей расходов. Попробуйте еще раз.", response=response)

    def get_rates(self):
        response = requests.get(self.url + "/get_rates")
        response.raise_for_status()
        data = response.json()
        return data

    def add_purpose(self, purpose: str):
        response = requests.post(self.url + "/add_purpose", json={"purpose_name": purpose})
        response.raise_for_status()
        data = response.json()
        return data
