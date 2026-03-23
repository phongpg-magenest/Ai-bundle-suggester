import os
import asyncio
import httpx

MAGENTO_URL = os.getenv("MAGENTO_URL", "https://cypher.izysync.com")
MAGENTO_TOKEN = os.getenv("MAGENTO_TOKEN", "")

GRAPHQL_QUERY = """
query SearchProducts($search: String!) {
  products(search: $search, pageSize: 5) {
    items {
      sku
      name
      price_range {
        minimum_price {
          regular_price { value currency }
        }
      }
      small_image { url }
      url_key
    }
  }
}
"""

async def search_products(client: httpx.AsyncClient, keyword: str, exclude_sku: str) -> dict | None:
    try:
        resp = await client.post(
            f"{MAGENTO_URL}/graphql",
            json={"query": GRAPHQL_QUERY, "variables": {"search": keyword}},
            headers={"Authorization": f"Bearer {MAGENTO_TOKEN}"},
            timeout=8.0,
        )
        items = resp.json().get("data", {}).get("products", {}).get("items", [])
        for item in items:
            if item.get("sku") == exclude_sku:
                continue
            price = item["price_range"]["minimum_price"]["regular_price"]["value"]
            return {
                "sku": item["sku"],
                "name": item["name"],
                "price": price,
                "image": item["small_image"]["url"],
                "url": f"{MAGENTO_URL}/{item['url_key']}.html",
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
