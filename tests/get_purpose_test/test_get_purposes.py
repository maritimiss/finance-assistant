def test_get_purposes(test_client, expense_purpose_factory):
    response = test_client.get("/get_purposes")
    assert response.status_code == 200
    jsoned_response = response.json
    assert jsoned_response['data']
    data = jsoned_response['data']
    assert len(data) == len(set(data))
    assert set(data) == {'Кафе', 'Продукты'}
