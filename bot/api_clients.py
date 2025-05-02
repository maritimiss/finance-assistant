import requests


class FinanceApiClient:
    def __init__(self, url: str):
        self.url = url

    def ping(self):
        response = requests.get(self.url + "/ping")
        response.raise_for_status()
        data = response.json()
        return data

    def add_purpose(self, purpose: str):
        response = requests.post(self.url + "/add_purpose", json={"purpose_name": purpose})
        response.raise_for_status()
        data = response.json()
        return data


if __name__ == "__main__":
    client = FinanceApiClient("http://127.0.0.1:5001")
    print(client.ping())
