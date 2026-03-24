import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()

MAGENTO_URL = os.getenv("MAGENTO_URL", "https://cypher.izysync.com")
MAGENTO_TOKEN = os.getenv("MAGENTO_TOKEN", "")

async def search_products(client: httpx.AsyncClient, keyword: str, exclude_sku: str) -> dict | None:
    try:
        params = {
            "searchCriteria[filterGroups][0][filters][0][field]": "name",
            "searchCriteria[filterGroups][0][filters][0][value]": f"%{keyword}%",
            "searchCriteria[filterGroups][0][filters][0][conditionType]": "like",
            "searchCriteria[filterGroups][1][filters][0][field]": "visibility",
            "searchCriteria[filterGroups][1][filters][0][value]": "4",
            "searchCriteria[filterGroups][1][filters][0][conditionType]": "eq",
            "searchCriteria[pageSize]": "5",
            "fields": "items[sku,name,price,media_gallery_entries,custom_attributes]",
        }
        resp = await client.get(
            f"{MAGENTO_URL}/rest/default/V1/products",
            params=params,
            headers={"Authorization": f"Bearer {MAGENTO_TOKEN}"},
            timeout=3.0,
        )
        items = resp.json().get("items", [])
        for item in items:
            if item.get("sku") == exclude_sku:
                continue
            media = item.get("media_gallery_entries", [])
            image_file = media[0]["file"] if media else ""
            image_url = f"{MAGENTO_URL}/media/catalog/product{image_file}" if image_file else ""
            attrs = {a["attribute_code"]: a["value"] for a in item.get("custom_attributes", [])}
            url_key = attrs.get("url_key", item["sku"].lower())
            price = item.get("price", 0)
            # configurable products have price=0, get min price from variant
            if not price:
                try:
                    vr = await client.get(
                        f"{MAGENTO_URL}/rest/default/V1/configurable-products/{item['sku']}/children",
                        headers={"Authorization": f"Bearer {MAGENTO_TOKEN}"},
                        timeout=3.0,
                    )
                    variants = vr.json()
                    if isinstance(variants, list) and variants:
                        price = min((v.get("price", 0) for v in variants), default=0)
                except Exception:
                    pass
            return {
                "sku": item["sku"],
                "name": item["name"],
                "price": price,
                "image": image_url,
                "url": f"{MAGENTO_URL}/{url_key}.html",
                "keyword": keyword,
            }
    except Exception:
        pass
    return None

async def get_bundle_products(keywords: list[str], exclude_sku: str) -> list[dict]:
    async with httpx.AsyncClient() as client:
        tasks = [search_products(client, kw, exclude_sku) for kw in keywords]
        results = await asyncio.gather(*tasks)
    return [r for r in results if r is not None]
