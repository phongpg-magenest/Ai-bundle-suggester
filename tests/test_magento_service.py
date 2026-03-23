import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from services.magento_service import search_products, get_bundle_products

MOCK_GRAPHQL_RESPONSE = {
    "data": {
        "products": {
            "items": [
                {
                    "sku": "VP11-XS-Black",
                    "name": "Voyage Yoga Pant",
                    "price_range": {
                        "minimum_price": {
                            "regular_price": {"value": 32.0, "currency": "USD"}
                        }
                    },
                    "small_image": {"url": "https://cypher.izysync.com/media/vp.jpg"},
                    "url_key": "voyage-yoga-pant"
                }
            ]
        }
    }
}

@pytest.mark.asyncio
async def test_search_products_returns_product():
    mock_response = MagicMock()
    mock_response.json.return_value = MOCK_GRAPHQL_RESPONSE

    mock_client = AsyncMock()
    mock_client.post.return_value = mock_response

    result = await search_products(mock_client, "jogger pants", exclude_sku="MH01")

    assert result is not None
    assert result["sku"] == "VP11-XS-Black"
    assert result["keyword"] == "jogger pants"
    assert "name" in result
    assert "price" in result
    assert "image" in result
    assert "url" in result

@pytest.mark.asyncio
async def test_search_products_returns_none_on_empty():
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": {"products": {"items": []}}}

    mock_client = AsyncMock()
    mock_client.post.return_value = mock_response

    result = await search_products(mock_client, "xyz not found", exclude_sku="MH01")
    assert result is None

@pytest.mark.asyncio
async def test_search_products_excludes_input_sku():
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": {
            "products": {
                "items": [
                    {
                        "sku": "MH01",
                        "name": "Same Product",
                        "price_range": {"minimum_price": {"regular_price": {"value": 10.0, "currency": "USD"}}},
                        "small_image": {"url": "https://example.com/img.jpg"},
                        "url_key": "same-product"
                    }
                ]
            }
        }
    }
    mock_client = AsyncMock()
    mock_client.post.return_value = mock_response

    result = await search_products(mock_client, "hoodie", exclude_sku="MH01")
    assert result is None

@pytest.mark.asyncio
async def test_get_bundle_products_runs_parallel():
    with patch("services.magento_service.search_products", new_callable=AsyncMock) as mock_search:
        mock_search.return_value = {"sku": "ABC", "name": "Test", "price": 10.0, "image": "x", "url": "y", "keyword": "pants"}
        results = await get_bundle_products(["jogger pants", "sneakers"], exclude_sku="MH01")

    assert len(results) == 2

@pytest.mark.asyncio
async def test_get_bundle_products_filters_none():
    with patch("services.magento_service.search_products", new_callable=AsyncMock) as mock_search:
        mock_search.side_effect = [
            {"sku": "ABC", "name": "Test", "price": 10.0, "image": "x", "url": "y", "keyword": "pants"},
            None
        ]
        results = await get_bundle_products(["jogger pants", "xyz"], exclude_sku="MH01")

    assert len(results) == 1
