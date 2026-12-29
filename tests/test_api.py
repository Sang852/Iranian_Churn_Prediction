"""Kiểm tra API: input đúng, thiếu, sai miền giá trị, ngoài khoảng đã học."""
import re

import pytest
from fastapi.testclient import TestClient

from app.main import app

VALID_CUSTOMER = {
    "customer_code": "KH001",
    "call_failure": 5,
    "complains": 1,
    "subscription_length": 30,
    "charge_amount": 0,
    "seconds_of_use": 800,
    "frequency_of_use": 20,
    "frequency_of_sms": 10,
    "distinct_called_numbers": 8,
    "age_group": 3,
    "tariff_plan": 1,
    "status": 2,
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def post_customer(client, **changes):
    return client.post(
        "/api/churn-score", json={"customers": [{**VALID_CUSTOMER, **changes}]})


def test_valid_customer_returns_score(client):
    response = post_customer(client)
    assert response.status_code == 200
    result = response.json()["results"][0]
    assert 0 <= result["churn_probability"] <= 1
    assert result["priority"] in ["Cao", "Trung bình", "Theo dõi", "Thấp"]
    assert result["warnings"] == []


def test_missing_field_is_rejected(client):
    customer = {k: v for k, v in VALID_CUSTOMER.items() if k != "status"}
    response = client.post("/api/churn-score", json={"customers": [customer]})
    assert response.status_code == 422
    assert response.json()["errors"][0]["field"] == "customers.0.status"


@pytest.mark.parametrize("changes", [
    {"seconds_of_use": -5},
    {"age_group": 9},
    {"complains": "abc"},
    {"customer_code": "0912345678"},
    {"phone_number": "0912345678"},
])
def test_invalid_input_is_rejected(client, changes):
    response = post_customer(client, **changes)
    assert response.status_code == 422
    assert "0912345678" not in response.text


def test_out_of_training_range_returns_warning(client):
    response = post_customer(client, seconds_of_use=50000)
    assert response.status_code == 200
    assert len(response.json()["results"][0]["warnings"]) == 1


def test_empty_list_is_rejected(client):
    assert client.post("/api/churn-score", json={"customers": []}).status_code == 422


def test_model_info(client):
    response = client.get("/api/model-info")
    assert response.status_code == 200
    assert "thresholds" in response.json()


@pytest.mark.parametrize("path", ["/", "/explore", "/predict", "/dashboard"])
def test_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_demo_files_load(client):
    for name in ["customers", "cases", "errors"]:
        assert client.get(f"/demo/{name}.csv").status_code == 200
    assert client.get("/demo/khong_co.csv").status_code == 404


def test_every_figure_on_pages_exists(client):
    for page in ["/explore", "/dashboard"]:
        figures = set(re.findall(r'src="(/figures/[^"]+)"', client.get(page).text))
        assert figures
        for figure in figures:
            assert client.get(figure).status_code == 200, figure
