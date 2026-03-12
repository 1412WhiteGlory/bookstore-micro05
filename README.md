# Bookstore Microservices - Assignment 5

Hệ thống microservices cho cửa hàng sách online với 12 dịch vụ độc lập.

## Kiến trúc hệ thống

### 12 Microservices

1. **Customer Service** (Port 8001)
   - Quản lý thông tin khách hàng
   - Tự động tạo giỏ hàng khi đăng ký
   - Endpoint: `/customers/`

2. **Book Service** (Port 8002)
   - Quản lý danh mục sách
   - CRUD operations cho sách
   - Endpoint: `/books/`

3. **Cart Service** (Port 8003)
   - Quản lý giỏ hàng
   - Thêm/sửa/xóa sản phẩm trong giỏ
   - Endpoints: `/carts/`, `/cart-items/`, `/cart-items/<id>/`

4. **Staff Service** (Port 8004)
   - Quản lý nhân viên
   - Proxy CRUD sách thông qua Book Service
   - Endpoint: `/staff/`, `/staff/books/`

5. **Pay Service** (Port 8005)
   - Xử lý thanh toán
   - Tạo transaction ID
   - Mô phỏng thanh toán thành công/thất bại
   - Endpoint: `/payments/`

6. **Ship Service** (Port 8006)
   - Quản lý vận chuyển
   - Tạo mã tracking
   - Cập nhật trạng thái giao hàng
   - Endpoint: `/shipments/`, `/shipments/track/<tracking_number>/`

7. **Comment-Rate Service** (Port 8007)
   - Đánh giá và bình luận sách
   - Tính toán rating trung bình
   - Endpoint: `/reviews/`, `/books/<book_id>/stats/`

8. **Catalog Service** (Port 8008)
   - Phân loại sách theo danh mục
   - Quản lý category
   - Sách nổi bật (featured books)
   - Endpoint: `/categories/`, `/catalogs/`, `/featured/`

9. **Order Service** (Port 8009)
   - Tạo đơn hàng từ giỏ hàng
   - Trigger payment và shipping
   - Endpoint: `/orders/`

10. **Manager Service** (Port 8010)
    - Quản lý manager
    - Dashboard thống kê tổng hợp
    - Báo cáo kinh doanh
    - Endpoint: `/managers/`, `/dashboard/`, `/reports/`

11. **Recommender AI Service** (Port 8011)
    - Gợi ý sách cho khách hàng
    - Sách trending
    - Sách tương tự
    - User preferences
    - Endpoint: `/recommendations/customer/<id>/`, `/trending/`, `/similar/<book_id>/`

12. **API Gateway** (Port 8000)
    - Giao diện web frontend
    - Tổng hợp các microservices
    - Landing page: http://localhost:8000/

## Yêu cầu hệ thống

- Docker Desktop
- Docker Compose

## Cài đặt và chạy

### Bước 1: Build tất cả services

```powershell
docker-compose build
```

### Bước 2: Khởi động tất cả services

```powershell
docker-compose up
```

### Bước 3: Truy cập ứng dụng

Mở trình duyệt và truy cập:
- **API Gateway**: http://localhost:8000/
- Các microservices khác sử dụng ports 8001-8011 như mô tả ở trên

## Kiểm tra từng service

### 1. Tạo khách hàng mới

```powershell
curl -X POST http://localhost:8001/customers/ `
  -H "Content-Type: application/json" `
  -d '{"name": "John Doe", "email": "john@example.com"}'
```

### 2. Thêm sách

```powershell
curl -X POST http://localhost:8002/books/ `
  -H "Content-Type: application/json" `
  -d '{"title": "Harry Potter", "author": "J.K. Rowling", "price": 25.99, "stock": 100}'
```

### 3. Thêm sách vào giỏ hàng

```powershell
curl -X POST http://localhost:8003/cart-items/ `
  -H "Content-Type: application/json" `
  -d '{"cart": 1, "book_id": 1, "quantity": 2}'
```

### 4. Xem giỏ hàng

```powershell
curl http://localhost:8003/carts/1/
```

### 5. Cập nhật số lượng trong giỏ

```powershell
curl -X PUT http://localhost:8003/cart-items/1/ `
  -H "Content-Type: application/json" `
  -d '{"quantity": 5}'
```

### 6. Tạo đơn hàng

```powershell
curl -X POST http://localhost:8009/orders/ `
  -H "Content-Type: application/json" `
  -d '{"customer_id": 1}'
```

### 7. Kiểm tra thanh toán

```powershell
curl http://localhost:8005/payments/order/1/
```

### 8. Theo dõi vận chuyển

```powershell
curl http://localhost:8006/shipments/order/1/
```

### 9. Đánh giá sách

```powershell
curl -X POST http://localhost:8007/reviews/ `
  -H "Content-Type: application/json" `
  -d '{"customer_id": 1, "book_id": 1, "rating": 5, "comment": "Great book!"}'
```

### 10. Xem gợi ý cho khách hàng

```powershell
curl http://localhost:8011/recommendations/customer/1/
```

### 11. Dashboard quản lý

```powershell
curl http://localhost:8010/dashboard/
```

## Dừng hệ thống

```powershell
docker-compose down
```

Xóa cả volumes (database):

```powershell
docker-compose down -v
```

## Cấu trúc thư mục

```
bookstore-micro05/
├── api-gateway/
├── book-service/
├── cart-service/
├── catalog-service/
├── comment-rate-service/
├── customer-service/
├── manager-service/
├── order-service/
├── pay-service/
├── recommender-ai-service/
├── ship-service/
├── staff-service/
└── docker-compose.yml
```

## Công nghệ sử dụng

- **Backend**: Django 5.1.2 + Django REST Framework 3.14.0
- **Database**: SQLite (mỗi service có database riêng)
- **Container**: Docker + Docker Compose
- **Inter-service Communication**: HTTP REST API (requests library)

## Đặc điểm kỹ thuật

### Database Independence
Mỗi microservice có database SQLite riêng, đảm bảo tính độc lập và dễ scale.

### Service Communication
- REST API với timeout 5s
- Error handling cho service unavailable
- Loose coupling giữa các services

### Auto-initialization
- Database migrations tự động chạy khi build
- No manual migration required

### Business Logic
- **Customer Service**: Tự động tạo cart khi customer đăng ký
- **Cart Service**: Validate book tồn tại trước khi thêm vào cart
- **Order Service**: Tự động trigger payment và shipping khi tạo order
- **Pay Service**: Mô phỏng 90% success rate cho payment
- **Ship Service**: Tự động generate tracking number và estimated delivery
- **Recommender AI**: Mock AI algorithm với scoring và trending

## Troubleshooting

### Lỗi connection refused
- Đợi tất cả containers khởi động hoàn toàn (30-60 giây)
- Kiểm tra logs: `docker-compose logs <service-name>`

### Lỗi migration
Đã được xử lý tự động trong Dockerfile với:
```dockerfile
RUN python manage.py makemigrations app && python manage.py migrate
```

### Port conflicts
Đảm bảo ports 8000-8011 không bị chiếm bởi process khác.

## Assignment 5 Requirements Checklist

✅ **Functional Requirements**
1. ✅ Thêm sách vào giỏ hàng (cart-service `/cart-items/` POST)
2. ✅ Xem sách trong giỏ hàng (cart-service `/carts/<customer_id>/` GET)
3. ✅ Cập nhật giỏ hàng (cart-service `/cart-items/<id>/` PUT/DELETE)
4. ✅ Xem danh sách sách (book-service `/books/` GET)

✅ **Non-functional Requirements**
1. ✅ Microservices architecture (12 independent services)
2. ✅ Independent databases (SQLite per service)
3. ✅ Docker containerization
4. ✅ REST API communication
5. ✅ API Gateway pattern

✅ **Services Implemented**
- All 12 services fully functional
- Complete CRUD operations
- Inter-service communication
- Error handling
- Auto-initialization

## Tác giả

Assignment 5 - Microservices Architecture
