from fastapi import APIRouter
from pydantic import BaseModel
from services.gemini_service import get_keywords
from services.magento_service import get_bundle_products

router = APIRouter()

_cache: dict[str, list[dict]] = {}

class SuggestRequest(BaseModel):
    product_name: str
    category: str
    sku: str = ""
    color: str = ""

class SuggestResponse(BaseModel):
    success: bool
    message: str
    suggestions: list[dict]

@router.post("/suggest", response_model=SuggestResponse)
async def suggest(req: SuggestRequest):
    cache_key = req.sku or req.product_name
    if cache_key in _cache:
        return SuggestResponse(success=True, message="Hoàn thiện phong cách của bạn", suggestions=_cache[cache_key])

    keywords = await get_keywords(req.product_name, req.category, req.color)
    if not keywords:
        return SuggestResponse(success=False, message="Không thể lấy gợi ý sản phẩm", suggestions=[])

    suggestions = await get_bundle_products(keywords, exclude_sku=req.sku)
    if not suggestions:
        return SuggestResponse(success=False, message="Không tìm thấy sản phẩm phù hợp", suggestions=[])

    _cache[cache_key] = suggestions
    return SuggestResponse(success=True, message="Hoàn thiện phong cách của bạn", suggestions=suggestions)
