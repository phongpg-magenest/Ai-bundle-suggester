# AI Bundle Suggester

API gợi ý sản phẩm kết hợp (bundle) cho cửa hàng Magento 2, sử dụng Gemini AI để phân tích sản phẩm hiện tại và đề xuất các sản phẩm phù hợp để hoàn thiện outfit.

---

## Luồng hoạt động

```
POST /suggest
     ↓
Nhận thông tin sản phẩm (tên, danh mục, màu sắc, SKU)
     ↓
Gemini AI (gemini-2.5-flash-lite)
→ Phân tích phong cách, màu sắc
→ Trả về 3 từ khóa sản phẩm phù hợp (vd: ["pant", "tee", "watch"])
     ↓
Magento 2 REST API
→ Tìm kiếm sản phẩm theo từng từ khóa
→ Lấy ảnh, giá, URL sản phẩm
     ↓
Trả về danh sách 3 sản phẩm gợi ý
```

**Từ khóa AI được dùng:** `hoodie`, `jacket`, `pant`, `short`, `tee`, `tank`, `backpack`, `tote`, `watch`

**Quy tắc phối đồ:**
- Top (hoodie, jacket, tee, tank) → gợi ý 1 bottom + 1 phụ kiện/top khác
- Bottom (pant, short) → gợi ý 2 top + 1 phụ kiện
- Túi/đồng hồ → gợi ý 2 trang phục hoàn chỉnh outfit
- Phối màu: xanh lá → đen/navy/trắng | đỏ → đen/xám/trắng | đen → bất kỳ màu nào

---

## Cài đặt

### 1. Cài thư viện

```bash
pip install -r requirements.txt
```

### 2. Cấu hình `.env`

Tạo file `.env` từ `.env.example`:

```bash
cp .env.example .env
```

Điền thông tin:

```env
GEMINI_API_KEY=your_gemini_api_key
MAGENTO_URL=https://cypher.izysync.com
MAGENTO_TOKEN=your_magento_bearer_token
PORT=8001
```

| Biến | Mô tả |
|------|-------|
| `GEMINI_API_KEY` | API key của Google Gemini (lấy tại [aistudio.google.com](https://aistudio.google.com)) |
| `MAGENTO_URL` | URL gốc của store Magento 2 |
| `MAGENTO_TOKEN` | Bearer token Magento 2 (Admin → System → Integrations) |
| `PORT` | Port chạy server (mặc định: 8001) |

### 3. Khởi động server

```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### 4. Chạy bằng Docker

```bash
docker build -t ai-bundle-suggester .
docker run -d --env-file .env -p 8001:8001 ai-bundle-suggester
```

---

## API

### `POST /suggest`

Gợi ý sản phẩm kết hợp cho một sản phẩm đang xem.

**Request body (JSON):**

| Field | Type | Bắt buộc | Mô tả |
|-------|------|----------|-------|
| `product_name` | String | ✅ | Tên sản phẩm (vd: `"Argus All-Weather Tank"`) |
| `category` | String | ✅ | Danh mục sản phẩm (vd: `"tank"`, `"jacket"`, `"pant"`) |
| `sku` | String | ❌ | SKU sản phẩm — dùng để loại trừ khỏi kết quả và làm cache key |
| `color` | String | ❌ | Màu sắc sản phẩm (vd: `"black"`, `"green"`) — ảnh hưởng đến phối màu |

**Response:**

```json
{
  "success": true,
  "message": "Hoàn thiện phong cách của bạn",
  "suggestions": [
    {
      "sku": "MH01-XS-Black",
      "name": "Chaz Kangeroo Hoodie",
      "price": 52,
      "image": "https://cypher.izysync.com/media/catalog/product/m/h/mh01-black_main_1.jpg",
      "url": "https://cypher.izysync.com/chaz-kangeroo-hoodie.html",
      "keyword": "hoodie"
    },
    {
      "sku": "MP11-32-Black",
      "name": "Zeppelin Yoga Pant",
      "price": 72,
      "image": "https://cypher.izysync.com/media/catalog/product/m/p/mp11-black_main_1.jpg",
      "url": "https://cypher.izysync.com/zeppelin-yoga-pant.html",
      "keyword": "pant"
    },
    {
      "sku": "24-MG04",
      "name": "Luma Analog Watch",
      "price": 64,
      "image": "https://cypher.izysync.com/media/catalog/product/m/g/mg04-bk-0.jpg",
      "url": "https://cypher.izysync.com/luma-analog-watch.html",
      "keyword": "watch"
    }
  ]
}
```

**Response khi thất bại:**

```json
{
  "success": false,
  "message": "Không tìm thấy sản phẩm phù hợp",
  "suggestions": []
}
```

| Field | Type | Mô tả |
|-------|------|-------|
| `success` | Boolean | `true` nếu tìm được gợi ý |
| `message` | String | Thông báo hiển thị cho người dùng |
| `suggestions` | Array | Danh sách tối đa 3 sản phẩm gợi ý |
| `suggestions[].sku` | String | SKU sản phẩm Magento 2 |
| `suggestions[].name` | String | Tên sản phẩm |
| `suggestions[].price` | Number | Giá (VND hoặc USD tùy store) |
| `suggestions[].image` | String | URL ảnh đại diện |
| `suggestions[].url` | String | URL trang sản phẩm |
| `suggestions[].keyword` | String | Từ khóa AI dùng để tìm sản phẩm này |

> **Lưu ý:** Kết quả được cache theo `sku` (hoặc `product_name` nếu không có SKU). Cùng một sản phẩm sẽ trả về ngay lập tức từ cache mà không gọi lại AI.

---

## Test bằng HTML

File `AI_PRW_BS_V1.0.html` là giao diện thử nghiệm trực quan. Mở trực tiếp trên trình duyệt:

```
Mở file AI_PRW_BS_V1.0.html bằng browser
```

Giao diện cho phép:
- Nhập thông tin sản phẩm (tên, danh mục, SKU, màu)
- Gọi API `/suggest` và hiển thị kết quả dạng card sản phẩm
- Xem ảnh, tên, giá và link đến từng sản phẩm gợi ý

> **Lưu ý CORS:** Nếu gặp lỗi CORS khi mở file HTML trực tiếp, serve file qua HTTP server:
> ```bash
> python3 -m http.server 9000
> # Mở: http://localhost:9000/AI_PRW_BS_V1.0.html
> ```

---

## Test bằng curl

```bash
curl -X POST http://localhost:8001/suggest \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "Argus All-Weather Tank",
    "category": "tank",
    "sku": "MT07-XS-Gray",
    "color": "gray"
  }'
```

---

## Test bằng Postman

**Method:** `POST`
**URL:** `http://localhost:8001/suggest`
**Body** → `raw` → `JSON`:

```json
{
  "product_name": "Argus All-Weather Tank",
  "category": "tank",
  "sku": "MT07-XS-Gray",
  "color": "gray"
}
```

---

## Cấu trúc thư mục

```
ai-bundle-suggester/
├── main.py                  # FastAPI app, CORS config
├── routers/
│   └── suggest.py           # POST /suggest endpoint + in-memory cache
├── services/
│   ├── gemini_service.py    # Gọi Gemini AI → sinh từ khóa
│   └── magento_service.py   # Tìm sản phẩm qua Magento 2 REST API
├── AI_PRW_BS_V1.0.html      # Giao diện test HTML
├── AI_PRW_BS_Workflow_V1.0.svg  # Sơ đồ luồng hoạt động
├── requirements.txt
├── Dockerfile
└── .env.example
```
