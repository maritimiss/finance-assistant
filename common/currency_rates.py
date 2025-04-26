def get_currency_data(db_client):
    """Получает id и список кодов валют из БД."""
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT id, code FROM currency")
            currency_data = cursor.fetchall()
            return {code: currency_id for currency_id, code in currency_data}
