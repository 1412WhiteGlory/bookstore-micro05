"""
URL configuration for api_gateway project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.http import HttpResponse
from .views import (book_list, view_cart, api_add_to_cart, api_cart_item,
                    api_clear_cart, api_checkout, checkout_success, system_docs,
                    admin_dashboard, api_admin_books, api_admin_book_detail,
                    api_book_reviews, api_submit_review)

def home(request):
    return HttpResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Bookstore Microservices</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 50px; background: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #333; }
            ul { list-style: none; padding: 0; }
            li { margin: 15px 0; }
            a { color: #007bff; text-decoration: none; font-size: 18px; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏪 Bookstore Microservices API Gateway</h1>
            <p>Welcome to the Bookstore Microservices Architecture - Assignment 5</p>
            <h3>Available Endpoints:</h3>
            <ul>
                <li>📚 <a href="/books/">View Books</a> - Browse book catalog</li>
                <li>🛒 <a href="/cart/1/">View Cart (Customer 1)</a> - View shopping cart</li>
            </ul>
            <h3>Microservices:</h3>
            <ul>
                <li>Customer Service: <a href="http://localhost:8001/customers/" target="_blank">http://localhost:8001</a></li>
                <li>Book Service: <a href="http://localhost:8002/books/" target="_blank">http://localhost:8002</a></li>
                <li>Cart Service: <a href="http://localhost:8003/carts/" target="_blank">http://localhost:8003</a></li>
                <li>Staff Service: <a href="http://localhost:8004/staff/" target="_blank">http://localhost:8004</a></li>
                <li>Pay Service: <a href="http://localhost:8005/payments/" target="_blank">http://localhost:8005</a></li>
                <li>Ship Service: <a href="http://localhost:8006/shipments/" target="_blank">http://localhost:8006</a></li>
                <li>Comment/Rate Service: <a href="http://localhost:8007/reviews/" target="_blank">http://localhost:8007</a></li>
                <li>Catalog Service: <a href="http://localhost:8008/categories/" target="_blank">http://localhost:8008</a></li>
                <li>Order Service: <a href="http://localhost:8009/orders/" target="_blank">http://localhost:8009</a></li>
                <li>Manager Service: <a href="http://localhost:8010/dashboard/" target="_blank">http://localhost:8010</a></li>
                <li>Recommender AI Service: <a href="http://localhost:8011/trending/" target="_blank">http://localhost:8011</a></li>
            </ul>
        </div>
    </body>
    </html>
    """)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('books/', book_list, name='books'),
    path('cart/<int:customer_id>/', view_cart, name='cart'),
    path('api/cart/add/', api_add_to_cart, name='api-add-to-cart'),
    path('api/cart/items/<int:pk>/', api_cart_item, name='api-cart-item'),
    path('api/cart/<int:customer_id>/clear/', api_clear_cart, name='api-clear-cart'),
    path('api/checkout/', api_checkout, name='api-checkout'),
    path('order/success/<int:order_id>/', checkout_success, name='checkout-success'),
    path('docs/', system_docs, name='docs'),
    # ── Admin ──
    path('manage/', admin_dashboard, name='admin-dashboard'),
    path('api/admin/books/', api_admin_books, name='api-admin-books'),
    path('api/admin/books/<int:pk>/', api_admin_book_detail, name='api-admin-book-detail'),
    # ── Reviews ──
    path('api/reviews/book/<int:book_id>/', api_book_reviews, name='api-book-reviews'),
    path('api/reviews/', api_submit_review, name='api-submit-review'),
]
