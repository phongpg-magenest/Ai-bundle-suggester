from fastapi import APIRouter
from pydantic import BaseModel
from services.gemini_service import get_keywords
from services.magento_service import get_bundle_products

router = APIRouter()

class SuggestRequest(BaseModel):
    product_name: str
    category: str
    sku: str = ""

class SuggestResponse(BaseModel):
    success: bool
    message: str
    suggestions: list[dict]

@router.post("/suggest", response_model=SuggestResponse)
async def suggest(req: SuggestRequest):
    keywords = await get_keywords(req.product_name, req.category)
    if not keywords:
        return SuggestResponse(
            success=False,
            message="Không thể lấy gợi ý sản phẩm",
            suggestions=[]
        )

    suggestions = await get_bundle_products(keywords, exclude_sku=req.sku)
    if not suggestions:
        return SuggestResponse(
            success=False,
            message="Không tìm thấy sản phẩm phù hợp",
            suggestions=[]
        )

    return SuggestResponse(
        success=True,
        message="Hoàn thiện phong cách của bạn",
        suggestions=suggestions
    )
