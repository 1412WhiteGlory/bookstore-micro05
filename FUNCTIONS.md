# Bookstore Microservices — Tài liệu Chức năng

> Cập nhật: 11/03/2026  
> Kiến trúc: Django REST Framework · Bootstrap 5.3 · Docker Compose

---

## Mục lục

1. [Tổng quan kiến trúc](#1-tổng-quan-kiến-trúc)
2. [API Gateway](#2-api-gateway--cổng-giao-tiếp-chính)
3. [Book Service](#3-book-service--quản-lý-sách)
4. [Cart Service](#4-cart-service--giỏ-hàng)
5. [Order Service](#5-order-service--đơn-hàng)
6. [Pay Service](#6-pay-service--thanh-toán)
7. [Ship Service](#7-ship-service--vận-chuyển)
8. [Customer Service](#8-customer-service--khách-hàng)
9. [Catalog Service](#9-catalog-service--danh-mục)
10. [Comment & Rate Service](#10-comment--rate-service--bình-luận--đánh-giá)
11. [Manager Service](#11-manager-service--quản-lý)
12. [Staff Service](#12-staff-service--nhân-viên)
13. [Recommender AI Service](#13-recommender-ai-service--gợi-ý-sách)
14. [Giao diện HTML](#14-giao-diện-html)
15. [Luồng nghiệp vụ chính](#15-luồng-nghiệp-vụ-chính)

---

## 1. Tổng quan kiến trúc

```
Trình duyệt
    │
    ▼  :8000
api-gateway  ──────────────────────────────────────────────────────┐
    │                                                               │
    ├──► book-service        :8002  (quản lý sách)                 │
    ├──► cart-service        :8003  (giỏ hàng)                     │
    ├──► order-service       :8009  (đơn hàng)                     │
    ├──► pay-service         :8005  (thanh toán)                   │
    ├──► ship-service        :8006  (vận chuyển)                   │
    ├──► customer-service    :8001  (khách hàng)                   │
    ├──► staff-service       :8004  (nhân viên)                    │
    ├──► catalog-service     :8008  (danh mục)                     │
    ├──► comment-rate-svc    :8007  (bình luận / đánh giá)         │
    ├──► manager-service     :8010  (báo cáo / quản lý)            │
    └──► recommender-ai-svc  :8011  (gợi ý AI)                     │
                                                                    │
    Tất cả kết nối qua Docker network: bookstore-network (bridge) ─┘
```

**Cấu hình Docker Compose:** [`docker-compose.yml`](docker-compose.yml)

| Service | Host port | Internal port |
|---|---|---|
| api-gateway | 8000 | 8000 |
| customer-service | 8001 | 8000 |
| book-service | 8002 | 8000 |
| cart-service | 8003 | 8000 |
| staff-service | 8004 | 8000 |
| pay-service | 8005 | 8000 |
| ship-service | 8006 | 8000 |
| comment-rate-service | 8007 | 8000 |
| catalog-service | 8008 | 8000 |
| order-service | 8009 | 8000 |
| manager-service | 8010 | 8000 |
| recommender-ai-service | 8011 | 8000 |

---

## 2. API Gateway — Cổng giao tiếp chính

**Thư mục:** `api-gateway/`  
**Cấu hình URL:** [`api-gateway/api_gateway/urls.py`](api-gateway/api_gateway/urls.py)  
**Logic view:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py)

### 2.1 URL Routing

| URL | View function | Dòng trong urls.py |
|---|---|---|
| `GET /` | `home` | [dòng 70](api-gateway/api_gateway/urls.py#L70) |
| `GET /books/` | `book_list` | [dòng 71](api-gateway/api_gateway/urls.py#L71) |
| `GET /cart/<customer_id>/` | `view_cart` | [dòng 72](api-gateway/api_gateway/urls.py#L72) |
| `POST /api/cart/add/` | `api_add_to_cart` | [dòng 73](api-gateway/api_gateway/urls.py#L73) |
| `PUT/DELETE /api/cart/items/<pk>/` | `api_cart_item` | [dòng 74](api-gateway/api_gateway/urls.py#L74) |
| `DELETE /api/cart/<customer_id>/clear/` | `api_clear_cart` | [dòng 75](api-gateway/api_gateway/urls.py#L75) |
| `POST /api/checkout/` | `api_checkout` | [dòng 76](api-gateway/api_gateway/urls.py#L76) |
| `GET /order/success/<order_id>/` | `checkout_success` | [dòng 77](api-gateway/api_gateway/urls.py#L77) |
| `GET /docs/` | `system_docs` | [dòng 78](api-gateway/api_gateway/urls.py#L78) |
| `GET /manage/` | `admin_dashboard` | [dòng 80](api-gateway/api_gateway/urls.py#L80) |
| `GET/POST /api/admin/books/` | `api_admin_books` | [dòng 81](api-gateway/api_gateway/urls.py#L81) |
| `PUT/DELETE /api/admin/books/<pk>/` | `api_admin_book_detail` | [dòng 82](api-gateway/api_gateway/urls.py#L82) |

### 2.2 View Functions chi tiết

#### `book_list` — Trang danh sách sách
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L14)
- **Dòng:** 14
- **Chức năng:** Gọi Book Service `GET /books/` → render template `books.html`
- **Template:** [`api-gateway/templates/books.html`](api-gateway/templates/books.html)

#### `view_cart` — Trang giỏ hàng
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L23)
- **Dòng:** 23
- **Chức năng:** Gọi Cart Service `GET /carts/<customer_id>/` → gọi Book Service để lấy tên sách, giá → render `cart.html`
- **Template:** [`api-gateway/templates/cart.html`](api-gateway/templates/cart.html)

#### `api_add_to_cart` — API thêm sách vào giỏ
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L59)
- **Dòng:** 59
- **Chức năng:** Proxy `POST /cart-items/` sang Cart Service · `@csrf_exempt`
- **Input:** `{ customer_id, book_id, quantity }`

#### `api_cart_item` — API cập nhật / xóa 1 item giỏ
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L71)
- **Dòng:** 71
- **Chức năng:** `PUT` → cập nhật số lượng; `DELETE` → xóa item · `@csrf_exempt`

#### `api_clear_cart` — API xóa toàn bộ giỏ hàng
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L91)
- **Dòng:** 91
- **Chức năng:** Proxy `DELETE /carts/<customer_id>/clear/` · `@csrf_exempt`

#### `api_checkout` — API thanh toán
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L104)
- **Dòng:** 104
- **Chức năng:** Proxy `POST /orders/` sang Order Service (Order Service tự gọi Cart, Pay, Ship) · `@csrf_exempt`
- **Input:** `{ customer_id, shipping_address, payment_method }`

#### `checkout_success` — Trang xác nhận đơn hàng
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L116)
- **Dòng:** 116
- **Chức năng:** Gọi Order/Pay/Ship Service để lấy thông tin đầy đủ → render `checkout_success.html`
- **Template:** [`api-gateway/templates/checkout_success.html`](api-gateway/templates/checkout_success.html)

#### `system_docs` — Trang tài liệu kỹ thuật
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L167)
- **Dòng:** 167
- **Template:** [`api-gateway/templates/docs.html`](api-gateway/templates/docs.html)

#### `admin_dashboard` — Trang quản trị admin
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L175)
- **Dòng:** 175
- **Chức năng:** Gọi Book/Order/Pay/Ship Service, gộp dữ liệu → render `admin_dashboard.html`
- **Template:** [`api-gateway/templates/admin_dashboard.html`](api-gateway/templates/admin_dashboard.html)

#### `api_admin_books` — API admin: danh sách / tạo sách
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L238)
- **Dòng:** 238
- **Chức năng:** `GET` → proxy lấy danh sách; `POST` → proxy tạo sách mới · `@csrf_exempt`

#### `api_admin_book_detail` — API admin: sửa / xóa sách
- **File:** [`api-gateway/api_gateway/views.py`](api-gateway/api_gateway/views.py#L259)
- **Dòng:** 259
- **Chức năng:** `PUT` → cập nhật sách; `DELETE` → xóa sách · `@csrf_exempt`

---

## 3. Book Service — Quản lý sách

**Thư mục:** `book-service/`  
**Port nội bộ:** `http://book-service:8000`  
**Model:** `Book` — [`book-service/app/models.py`](book-service/app/models.py#L3) — trường: `title`, `author`, `price`, `stock`  
**URL:** [`book-service/book_service/urls.py`](book-service/book_service/urls.py)  
**Views:** [`book-service/app/views.py`](book-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /books/` | `BookListCreate` | `get` | [dòng 9](book-service/app/views.py#L9) | Lấy toàn bộ danh sách sách |
| `POST /books/` | `BookListCreate` | `post` | [dòng 14](book-service/app/views.py#L14) | Tạo sách mới |
| `GET /books/<pk>/` | `BookDetail` | `get` | [dòng 29](book-service/app/views.py#L29) | Lấy thông tin 1 sách theo ID |
| `PUT /books/<pk>/` | `BookDetail` | `put` | [dòng 35](book-service/app/views.py#L35) | Cập nhật sách (partial=True) |
| `DELETE /books/<pk>/` | `BookDetail` | `delete` | [dòng 45](book-service/app/views.py#L45) | Xóa sách → trả về 204 |

**Helper nội bộ:**
- `get_object(pk)` — [`dòng 23`](book-service/app/views.py#L23): trả về `None` nếu không tồn tại (tránh exception 500)

**URL patterns:** [`book-service/book_service/urls.py`](book-service/book_service/urls.py#L22)
```
dòng 23  path('books/', BookListCreate.as_view())
dòng 24  path('books/<int:pk>/', BookDetail.as_view())
```

---

## 4. Cart Service — Giỏ hàng

**Thư mục:** `cart-service/`  
**Port nội bộ:** `http://cart-service:8000`  
**Models:** `Cart` ([dòng 3](cart-service/app/models.py#L3)), `CartItem` ([dòng 9](cart-service/app/models.py#L9))  
**Views:** [`cart-service/app/views.py`](cart-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `POST /carts/` | `CartCreate` | `post` | [dòng 11](cart-service/app/views.py#L11) | Tạo cart mới cho customer |
| `POST /cart-items/` | `AddCartItem` | `post` | [dòng 19](cart-service/app/views.py#L19) | Thêm sách vào giỏ; tự `get_or_create` cart; cộng dồn nếu sách đã có |
| `GET /carts/<customer_id>/` | `ViewCart` | `get` | [dòng 51](cart-service/app/views.py#L51) | Lấy danh sách item trong giỏ |
| `PUT /cart-items/<pk>/` | `UpdateCartItem` | `put` | [dòng 66](cart-service/app/views.py#L66) | Cập nhật số lượng item |
| `DELETE /cart-items/<pk>/` | `UpdateCartItem` | `delete` | [dòng 77](cart-service/app/views.py#L77) | Xóa 1 item khỏi giỏ |
| `DELETE /carts/<customer_id>/clear/` | `ClearCart` | `delete` | [dòng 90](cart-service/app/views.py#L90) | Xóa toàn bộ giỏ hàng |

**URL patterns:** [`cart-service/cart_service/urls.py`](cart-service/cart_service/urls.py#L22)
```
dòng 23  path('carts/', CartCreate)
dòng 24  path('cart-items/', AddCartItem)
dòng 25  path('cart-items/<int:pk>/', UpdateCartItem)
dòng 26  path('carts/<int:customer_id>/', ViewCart)
dòng 27  path('carts/<int:customer_id>/clear/', ClearCart)
```

---

## 5. Order Service — Đơn hàng

**Thư mục:** `order-service/`  
**Port nội bộ:** `http://order-service:8000`  
**Models:** `Order` ([dòng 3](order-service/app/models.py#L3)), `OrderItem` ([dòng 12](order-service/app/models.py#L12))  
**Views:** [`order-service/app/views.py`](order-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /orders/` | `OrderListCreate` | `get` | [dòng 13](order-service/app/views.py#L13) | Lấy toàn bộ danh sách đơn hàng |
| `POST /orders/` | `OrderListCreate` | `post` | [dòng 18](order-service/app/views.py#L18) | Tạo đơn hàng: lấy giỏ hàng → lấy giá sách từ Book Service → tạo Order+OrderItems → gọi Pay Service → gọi Ship Service |
| `GET /orders/<order_id>/` | `OrderDetail` | `get` | [dòng 86](order-service/app/views.py#L86) | Lấy thông tin 1 đơn hàng kèm items |

**Luồng xử lý `POST /orders/`:**
1. [dòng ~25](order-service/app/views.py#L25) Gọi Cart Service `GET /carts/<customer_id>/` lấy items
2. [dòng ~35](order-service/app/views.py#L35) Gọi Book Service `GET /books/<book_id>/` để lấy giá thực
3. [dòng ~55](order-service/app/views.py#L55) Tạo `Order` + `OrderItem` trong DB
4. [dòng ~65](order-service/app/views.py#L65) Gọi Pay Service `POST /payments/` (đồng bộ)
5. [dòng ~75](order-service/app/views.py#L75) Gọi Ship Service `POST /shipments/` (fire-and-forget)

**URL patterns:** [`order-service/order_service/urls.py`](order-service/order_service/urls.py#L6)
```
dòng 7  path('orders/', OrderListCreate)
dòng 8  path('orders/<int:order_id>/', OrderDetail)
```

---

## 6. Pay Service — Thanh toán

**Thư mục:** `pay-service/`  
**Port nội bộ:** `http://pay-service:8000`  
**Model:** `Payment` — [`pay-service/app/models.py`](pay-service/app/models.py#L4) — trường: `order_id`, `amount`, `method`, `status`, `transaction_id`  
**Views:** [`pay-service/app/views.py`](pay-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /payments/` | `PaymentListCreate` | `get` | [dòng 15](pay-service/app/views.py#L15) | Lấy toàn bộ giao dịch |
| `POST /payments/` | `PaymentListCreate` | `post` | [dòng 20](pay-service/app/views.py#L20) | Tạo giao dịch mới (gọi bởi Order Service) |
| `GET /payments/<pk>/` | `PaymentDetail` | `get` | [dòng 45](pay-service/app/views.py#L45) | Lấy 1 giao dịch theo ID |
| `GET /payments/order/<order_id>/` | `PaymentByOrder` | `get` | [dòng 58](pay-service/app/views.py#L58) | Lấy giao dịch theo order_id |

**URL patterns:** [`pay-service/pay_service/urls.py`](pay-service/pay_service/urls.py#L6)
```
dòng 7  path('payments/', PaymentListCreate)
dòng 8  path('payments/<int:pk>/', PaymentDetail)
dòng 9  path('payments/order/<int:order_id>/', PaymentByOrder)
```

---

## 7. Ship Service — Vận chuyển

**Thư mục:** `ship-service/`  
**Port nội bộ:** `http://ship-service:8000`  
**Model:** `Shipment` — [`ship-service/app/models.py`](ship-service/app/models.py#L4) — trường: `order_id`, `tracking_number`, `carrier`, `status`, `address`  
**Views:** [`ship-service/app/views.py`](ship-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /shipments/` | `ShipmentListCreate` | `get` | [dòng 16](ship-service/app/views.py#L16) | Lấy toàn bộ lô hàng |
| `POST /shipments/` | `ShipmentListCreate` | `post` | [dòng 21](ship-service/app/views.py#L21) | Tạo lô hàng mới (gọi bởi Order Service) |
| `GET /shipments/<pk>/` | `ShipmentDetail` | `get` | [dòng 46](ship-service/app/views.py#L46) | Lấy 1 lô hàng theo ID |
| `PUT /shipments/<pk>/` | `ShipmentDetail` | `put` | [dòng 54](ship-service/app/views.py#L54) | Cập nhật trạng thái vận chuyển |
| `GET /shipments/order/<order_id>/` | `ShipmentByOrder` | `get` | [dòng 70](ship-service/app/views.py#L70) | Lấy lô hàng theo order_id |
| `GET /shipments/track/<tracking_number>/` | `ShipmentTracking` | `get` | [dòng 80](ship-service/app/views.py#L80) | Tra cứu theo mã tracking |

**URL patterns:** [`ship-service/ship_service/urls.py`](ship-service/ship_service/urls.py#L11)
```
dòng 12  path('shipments/', ShipmentListCreate)
dòng 13  path('shipments/<int:pk>/', ShipmentDetail)
dòng 14  path('shipments/order/<int:order_id>/', ShipmentByOrder)
dòng 15  path('shipments/track/<str:tracking_number>/', ShipmentTracking)
```

---

## 8. Customer Service — Khách hàng

**Thư mục:** `customer-service/`  
**Port nội bộ:** `http://customer-service:8000`  
**Model:** `Customer` — [`customer-service/app/models.py`](customer-service/app/models.py#L3) — trường: `name`, `email`, `phone`, `address`  
**Views:** [`customer-service/app/views.py`](customer-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /customers/` | `CustomerListCreate` | `get` | [dòng 10](customer-service/app/views.py#L10) | Lấy toàn bộ khách hàng |
| `POST /customers/` | `CustomerListCreate` | `post` | [dòng 15](customer-service/app/views.py#L15) | Tạo khách hàng mới |

**URL patterns:** [`customer-service/customer_service/urls.py`](customer-service/customer_service/urls.py#L22)
```
dòng 23  path('customers/', CustomerListCreate)
```

---

## 9. Catalog Service — Danh mục

**Thư mục:** `catalog-service/`  
**Port nội bộ:** `http://catalog-service:8000`  
**Models:** `Category` ([dòng 4](catalog-service/app/models.py#L4)), `BookCatalog` ([dòng 19](catalog-service/app/models.py#L19))  
**Views:** [`catalog-service/app/views.py`](catalog-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /categories/` | `CategoryListCreate` | `get` | [dòng 13](catalog-service/app/views.py#L13) | Lấy danh sách thể loại |
| `POST /categories/` | `CategoryListCreate` | `post` | [dòng 18](catalog-service/app/views.py#L18) | Tạo thể loại mới |
| `GET /categories/<pk>/` | `CategoryDetail` | `get` | [dòng 32](catalog-service/app/views.py#L32) | Lấy 1 thể loại |
| `PUT /categories/<pk>/` | `CategoryDetail` | `put` | [dòng 40](catalog-service/app/views.py#L40) | Cập nhật thể loại |
| `DELETE /categories/<pk>/` | `CategoryDetail` | `delete` | [dòng 51](catalog-service/app/views.py#L51) | Xóa thể loại |
| `GET /catalogs/` | `BookCatalogListCreate` | `get` | [dòng 65](catalog-service/app/views.py#L65) | Lấy toàn bộ liên kết sách–danh mục |
| `POST /catalogs/` | `BookCatalogListCreate` | `post` | [dòng 70](catalog-service/app/views.py#L70) | Gán sách vào thể loại |
| `GET /catalogs/category/<category_id>/` | `BooksByCategory` | `get` | [dòng 82](catalog-service/app/views.py#L82) | Lấy sách theo thể loại |
| `GET /catalogs/book/<book_id>/` | `CategoriesByBook` | `get` | [dòng 92](catalog-service/app/views.py#L92) | Lấy thể loại của 1 sách |
| `GET /featured/` | `FeaturedBooks` | `get` | [dòng 102](catalog-service/app/views.py#L102) | Lấy sách nổi bật |

**URL patterns:** [`catalog-service/catalog_service/urls.py`](catalog-service/catalog_service/urls.py#L13)
```
dòng 14  path('categories/', CategoryListCreate)
dòng 15  path('categories/<int:pk>/', CategoryDetail)
dòng 16  path('catalogs/', BookCatalogListCreate)
dòng 17  path('catalogs/category/<int:category_id>/', BooksByCategory)
dòng 18  path('catalogs/book/<int:book_id>/', CategoriesByBook)
dòng 19  path('featured/', FeaturedBooks)
```

---

## 10. Comment & Rate Service — Bình luận / Đánh giá

**Thư mục:** `comment-rate-service/`  
**Port nội bộ:** `http://comment-rate-service:8000`  
**Model:** `Review` — [`comment-rate-service/app/models.py`](comment-rate-service/app/models.py#L4) — trường: `book_id`, `customer_id`, `rating`, `comment`, `created_at`  
**Views:** [`comment-rate-service/app/views.py`](comment-rate-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /reviews/` | `ReviewListCreate` | `get` | [dòng 14](comment-rate-service/app/views.py#L14) | Lấy toàn bộ đánh giá |
| `POST /reviews/` | `ReviewListCreate` | `post` | [dòng 19](comment-rate-service/app/views.py#L19) | Tạo đánh giá mới |
| `GET /reviews/<pk>/` | `ReviewDetail` | `get` | [dòng 33](comment-rate-service/app/views.py#L33) | Lấy 1 đánh giá |
| `PUT /reviews/<pk>/` | `ReviewDetail` | `put` | [dòng 41](comment-rate-service/app/views.py#L41) | Cập nhật đánh giá |
| `DELETE /reviews/<pk>/` | `ReviewDetail` | `delete` | [dòng 52](comment-rate-service/app/views.py#L52) | Xóa đánh giá |
| `GET /reviews/book/<book_id>/` | `ReviewByBook` | `get` | [dòng 65](comment-rate-service/app/views.py#L65) | Lấy bình luận của 1 sách |
| `GET /reviews/customer/<customer_id>/` | `ReviewByCustomer` | `get` | [dòng 75](comment-rate-service/app/views.py#L75) | Lấy bình luận của 1 khách hàng |
| `GET /books/<book_id>/stats/` | `BookRatingStats` | `get` | [dòng 85](comment-rate-service/app/views.py#L85) | Thống kê điểm trung bình của sách |

**URL patterns:** [`comment-rate-service/comment_rate_service/urls.py`](comment-rate-service/comment_rate_service/urls.py#L12)
```
dòng 13  path('reviews/', ReviewListCreate)
dòng 14  path('reviews/<int:pk>/', ReviewDetail)
dòng 15  path('reviews/book/<int:book_id>/', ReviewByBook)
dòng 16  path('reviews/customer/<int:customer_id>/', ReviewByCustomer)
dòng 17  path('books/<int:book_id>/stats/', BookRatingStats)
```

---

## 11. Manager Service — Quản lý

**Thư mục:** `manager-service/`  
**Port nội bộ:** `http://manager-service:8000`  
**Models:** `Manager` ([dòng 4](manager-service/app/models.py#L4)), `Report` ([dòng 18](manager-service/app/models.py#L18))  
**Views:** [`manager-service/app/views.py`](manager-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /managers/` | `ManagerListCreate` | `get` | [dòng 14](manager-service/app/views.py#L14) | Lấy danh sách quản lý |
| `POST /managers/` | `ManagerListCreate` | `post` | [dòng 19](manager-service/app/views.py#L19) | Tạo quản lý mới |
| `GET /managers/<pk>/` | `ManagerDetail` | `get` | [dòng 33](manager-service/app/views.py#L33) | Lấy 1 quản lý |
| `PUT /managers/<pk>/` | `ManagerDetail` | `put` | [dòng 41](manager-service/app/views.py#L41) | Cập nhật quản lý |
| `DELETE /managers/<pk>/` | `ManagerDetail` | `delete` | [dòng 52](manager-service/app/views.py#L52) | Xóa quản lý |
| `GET /reports/` | `ReportListCreate` | `get` | [dòng 66](manager-service/app/views.py#L66) | Lấy toàn bộ báo cáo |
| `POST /reports/` | `ReportListCreate` | `post` | [dòng 71](manager-service/app/views.py#L71) | Tạo báo cáo mới |
| `GET /reports/<pk>/` | `ReportDetail` | `get` | [dòng 83](manager-service/app/views.py#L83) | Lấy 1 báo cáo |
| `GET /dashboard/` | `DashboardStats` | `get` | [dòng 96](manager-service/app/views.py#L96) | Thống kê tổng quan hệ thống |

**URL patterns:** [`manager-service/manager_service/urls.py`](manager-service/manager_service/urls.py#L12)
```
dòng 13  path('managers/', ManagerListCreate)
dòng 14  path('managers/<int:pk>/', ManagerDetail)
dòng 15  path('reports/', ReportListCreate)
dòng 16  path('reports/<int:pk>/', ReportDetail)
dòng 17  path('dashboard/', DashboardStats)
```

---

## 12. Staff Service — Nhân viên

**Thư mục:** `staff-service/`  
**Port nội bộ:** `http://staff-service:8000`  
**Model:** `Staff` — [`staff-service/app/models.py`](staff-service/app/models.py#L3) — trường: `name`, `role`, `email`  
**Views:** [`staff-service/app/views.py`](staff-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /staff/` | `StaffListCreate` | `get` | [dòng 10](staff-service/app/views.py#L10) | Lấy danh sách nhân viên |
| `POST /staff/` | `StaffListCreate` | `post` | [dòng 15](staff-service/app/views.py#L15) | Tạo nhân viên mới |
| `GET /staff/books/` | `StaffManageBooks` | `get` | [dòng 24](staff-service/app/views.py#L24) | Nhân viên xem danh sách sách (proxy Book Service) |
| `POST /staff/books/` | `StaffManageBooks` | `post` | [dòng 31](staff-service/app/views.py#L31) | Nhân viên thêm sách (proxy Book Service) |

**URL patterns:** [`staff-service/staff_service/urls.py`](staff-service/staff_service/urls.py#L6)
```
dòng 7  path('staff/', StaffListCreate)
dòng 8  path('staff/books/', StaffManageBooks)
```

---

## 13. Recommender AI Service — Gợi ý sách

**Thư mục:** `recommender-ai-service/`  
**Port nội bộ:** `http://recommender-ai-service:8000`  
**Models:** `Recommendation` ([dòng 4](recommender-ai-service/app/models.py#L4)), `UserPreference` ([dòng 22](recommender-ai-service/app/models.py#L22))  
**Views:** [`recommender-ai-service/app/views.py`](recommender-ai-service/app/views.py)

| Endpoint | Class | Method | Dòng | Chức năng |
|---|---|---|---|---|
| `GET /recommendations/customer/<customer_id>/` | `RecommendationsForCustomer` | `get` | [dòng 14](recommender-ai-service/app/views.py#L14) | Lấy / tạo gợi ý theo customer; tự gọi `_generate_recommendations` nếu chưa có |
| *(nội bộ)* | `RecommendationsForCustomer` | `_generate_recommendations` | [dòng 29](recommender-ai-service/app/views.py#L29) | Thuật toán tạo gợi ý dựa trên sở thích + xu hướng |
| `PUT /recommendations/<pk>/` | `RecommendationDetail` | `put` | [dòng 69](recommender-ai-service/app/views.py#L69) | Đánh dấu gợi ý đã xem / đã mua |
| `GET /preferences/customer/<customer_id>/` | `UserPreferenceView` | `get` | [dòng 86](recommender-ai-service/app/views.py#L86) | Lấy sở thích của khách hàng |
| `POST /preferences/customer/<customer_id>/` | `UserPreferenceView` | `post` | [dòng 94](recommender-ai-service/app/views.py#L94) | Cập nhật / lưu sở thích |
| `GET /trending/` | `TrendingBooks` | `get` | [dòng 114](recommender-ai-service/app/views.py#L114) | Lấy sách xu hướng |
| `GET /similar/<book_id>/` | `SimilarBooks` | `get` | [dòng 135](recommender-ai-service/app/views.py#L135) | Lấy sách tương tự |

**URL patterns:** [`recommender-ai-service/recommender_ai_service/urls.py`](recommender-ai-service/recommender_ai_service/urls.py#L12)
```
dòng 13  path('recommendations/customer/<int:customer_id>/', RecommendationsForCustomer)
dòng 14  path('recommendations/<int:pk>/', RecommendationDetail)
dòng 15  path('preferences/customer/<int:customer_id>/', UserPreferenceView)
dòng 16  path('trending/', TrendingBooks)
dòng 17  path('similar/<int:book_id>/', SimilarBooks)
```

---

## 14. Giao diện HTML

Tất cả template nằm trong: `api-gateway/templates/`

| File | URL truy cập | Mô tả |
|---|---|---|
| [`books.html`](api-gateway/templates/books.html) | `GET /books/` | Trang catalog sách: lưới sách, thêm vào giỏ, toast notification, lưu customer_id vào localStorage |
| [`cart.html`](api-gateway/templates/cart.html) | `GET /cart/<customer_id>/` | Giỏ hàng: bảng items, nút +/−, xóa item, xóa cả giỏ, modal checkout 3 bước |
| [`checkout_success.html`](api-gateway/templates/checkout_success.html) | `GET /order/success/<order_id>/` | Xác nhận đơn: thông tin order, payment (transaction ID), shipment (tracking number), bảng items |
| [`admin_dashboard.html`](api-gateway/templates/admin_dashboard.html) | `GET /manage/` | Quản trị admin: stats cards, tab Books (CRUD modal, live search), tab Orders (expandable rows) |
| [`docs.html`](api-gateway/templates/docs.html) | `GET /docs/` | Tài liệu kỹ thuật: sidebar sticky, annotated code block, sơ đồ flow |

### Thư viện frontend

| Thư viện | CDN |
|---|---|
| Bootstrap 5.3.3 | `cdn.jsdelivr.net/npm/bootstrap@5.3.3` |
| Bootstrap Icons 1.11.3 | `cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3` |

---

## 15. Luồng nghiệp vụ chính

### Luồng 1: Khách hàng xem & thêm sách vào giỏ

```
Trình duyệt  GET /books/
    → api-gateway/views.py:14  book_list()
    → Book Service GET /books/
    → render books.html

Click "Add to Cart"
    → fetch POST /api/cart/add/
    → api-gateway/views.py:59  api_add_to_cart()
    → Cart Service POST /cart-items/   [views.py:19  AddCartItem.post()]
       · get_or_create(Cart, customer_id)
       · get_or_create(CartItem) → cộng dồn số lượng
```

### Luồng 2: Xem & cập nhật giỏ hàng

```
Trình duyệt  GET /cart/<customer_id>/
    → api-gateway/views.py:23  view_cart()
    → Cart Service GET /carts/<customer_id>/  [views.py:51]
    → Book Service GET /books/ → gộp tên, giá
    → render cart.html

Nhấn +/−
    → fetch PUT /api/cart/items/<pk>/
    → api-gateway/views.py:71  api_cart_item()
    → Cart Service PUT /cart-items/<pk>/  [views.py:66]

Nhấn 🗑
    → fetch DELETE /api/cart/items/<pk>/
    → Cart Service DELETE /cart-items/<pk>/  [views.py:77]
```

### Luồng 3: Thanh toán

```
Modal Checkout "Place Order"
    → fetch POST /api/checkout/  { customer_id, shipping_address, payment_method }
    → api-gateway/views.py:104  api_checkout()
    → Order Service POST /orders/   [views.py:18  OrderListCreate.post()]
       1. Cart Service GET /carts/<customer_id>/
       2. Book Service GET /books/<book_id>/  (lấy giá thực)
       3. INSERT Order + OrderItems
       4. Pay Service   POST /payments/
       5. Ship Service  POST /shipments/  (fire-and-forget)
    ← trả về { order_id }

Redirect  GET /order/success/<order_id>/
    → api-gateway/views.py:116  checkout_success()
    → Order, Pay, Ship Service để lấy đầy đủ thông tin
    → render checkout_success.html
```

### Luồng 4: Admin quản lý sách

```
Admin  GET /manage/
    → api-gateway/views.py:175  admin_dashboard()
    → Book Service GET /books/
    → Order Service GET /orders/ + Pay + Ship (enrichment)
    → render admin_dashboard.html

Thêm sách  → fetch POST /api/admin/books/
    → api-gateway/views.py:238  api_admin_books()
    → Book Service POST /books/   [views.py:14]

Sửa sách  → fetch PUT /api/admin/books/<pk>/
    → api-gateway/views.py:259  api_admin_book_detail()
    → Book Service PUT /books/<pk>/   [views.py:35  partial=True]

Xóa sách  → fetch DELETE /api/admin/books/<pk>/
    → api-gateway/views.py:259  api_admin_book_detail()
    → Book Service DELETE /books/<pk>/   [views.py:45] → 204
```
