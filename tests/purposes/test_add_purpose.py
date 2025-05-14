def test_add_purpose(test_client):
    response = test_client.post("/add_purpose", json={"purpose_name": "testpurpose"})
    assert response.status_code == 200
    jsoned_response = response.json
    assert jsoned_response["ok"]
    assert jsoned_response["ok"] is True


def test_add_purpose_422(test_client):
    response = test_client.post("/add_purpose", json={"purpose_name": 422})
    assert response.status_code == 422
    jsoned_response = response.json
    assert jsoned_response["error"]
    assert jsoned_response["ok"] is False


def test_add_purpose_403(test_client, expense_purpose_factory):
    expense_purpose_factory("testpurpose")
    response = test_client.post("/add_purpose", json={"purpose_name": "testpurpose"})
    assert response.status_code == 403
    jsoned_response = response.json
    assert jsoned_response["error"]
    assert jsoned_response["ok"] is False
