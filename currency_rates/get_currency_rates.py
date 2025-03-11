import requests

def get_currency_rates():
    url = "https://developer.sber-bank.by/api/rates/v1/currencyExchange"
    response = requests.get(url)
    data = response.json()
    print('Курсы валют:')
    print(data)

if __name__ == "__main__":
    get_currency_rates()

