import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from main import app

client = TestClient(app)

def test_suggest_returns_suggestions():
    with patch("routers.suggest.get_keywords", new_callable=AsyncMock) as mock_kw, \
         patch("routers.suggest.get_bundle_products", new_callable=AsyncMock) as mock_prod:

        mock_kw.return_value = ["jogger pants", "sneakers"]
        mock_prod.return_value = [
            {
                "sku": "VP11",
                "name": "Yoga Pant",
                "price": 32.0,
                "image": "https://example.com/img.jpg",
                "url": "https://example.com/yoga-pant.html",
                "keyword": "jogger pants"
            }
        ]

        resp = client.post("/suggest", json={
            "product_name": "Chaz Kangeroo Hoodie",
            "category": "Hoodies & Sweatshirts",
            "sku": "MH01"
        })

    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["message"] == "Hoàn thiện phong cách của bạn"
    assert len(data["suggestions"]) == 1
    assert data["suggestions"][0]["sku"] == "VP11"

def test_suggest_returns_false_on_gemini_failure():
    with patch("routers.suggest.get_keywords", new_callable=AsyncMock) as mock_kw:
        mock_kw.return_value = []

        resp = client.post("/suggest", json={
            "product_name": "Hoodie",
            "category": "Tops",
            "sku": ""
        })

    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is False
    assert data["suggestions"] == []

def test_suggest_returns_false_on_no_products():
    with patch("routers.suggest.get_keywords", new_callable=AsyncMock) as mock_kw, \
         patch("routers.suggest.get_bundle_products", new_callable=AsyncMock) as mock_prod:

        mock_kw.return_value = ["something"]
        mock_prod.return_value = []

        resp = client.post("/suggest", json={
            "product_name": "Hoodie",
            "category": "Tops",
            "sku": "MH01"
        })

    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is False

def test_suggest_missing_required_fields():
    resp = client.post("/suggest", json={"product_name": "Hoodie"})
    assert resp.status_code == 422
