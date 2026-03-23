import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from services.gemini_service import get_keywords

@pytest.mark.asyncio
async def test_get_keywords_returns_list():
    mock_response = MagicMock()
    mock_response.text = '["jogger pants", "sneakers", "cap"]'

    with patch("services.gemini_service.model.generate_content_async", new_callable=AsyncMock, return_value=mock_response):
        result = await get_keywords("Chaz Kangeroo Hoodie", "Hoodies & Sweatshirts")

    assert isinstance(result, list)
    assert len(result) >= 1
    assert all(isinstance(k, str) for k in result)

@pytest.mark.asyncio
async def test_get_keywords_returns_empty_on_error():
    with patch("services.gemini_service.model.generate_content_async", new_callable=AsyncMock, side_effect=Exception("API error")):
        result = await get_keywords("Hoodie", "Tops")

    assert result == []
