from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Order, OrderItem
from .serializers import OrderSerializer
import requests

PAY_SERVICE_URL = "http://pay-service:8000"
SHIP_SERVICE_URL = "http://ship-service:8000"
CART_SERVICE_URL = "http://cart-service:8000"
BOOK_SERVICE_URL = "http://book-service:8000"

class OrderListCreate(APIView):
    def get(self, request):
        orders = Order.objects.all()
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Create order from cart, trigger payment and shipping"""
        customer_id = request.data.get('customer_id')
        payment_method = request.data.get('payment_method', 'credit_card')
        shipping_address = request.data.get('shipping_address', '')
        customer_name = request.data.get('customer_name', 'Customer')
        phone = request.data.get('phone', '')

        # Get cart items
        try:
            cart_response = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/", timeout=5)
            cart_items = cart_response.json()
        except Exception:
            return Response({"error": "Cannot fetch cart"}, status=400)

        if not cart_items:
            return Response({"error": "Cart is empty"}, status=400)

        # Get real book prices from book-service
        try:
            books_response = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            books_map = {b['id']: b for b in books_response.json()}
        except Exception:
            books_map = {}

        # Calculate total using real prices
        total = sum(
            float(books_map.get(item.get('book_id'), {}).get('price', 0)) * item.get('quantity', 0)
            for item in cart_items
        )

        # Create order
        order = Order.objects.create(customer_id=customer_id, total_amount=total)
        for item in cart_items:
            book_info = books_map.get(item.get('book_id'), {})
            price = float(book_info.get('price', 0))
            OrderItem.objects.create(
                order=order,
                book_id=item.get('book_id'),
                quantity=item.get('quantity'),
                price=price,
            )

        # Trigger payment
        try:
            requests.post(f"{PAY_SERVICE_URL}/payments/", json={
                "order_id": order.id,
                "amount": float(total),
                "payment_method": payment_method,
            }, timeout=5)
        except Exception:
            pass

        # Trigger shipping
        try:
            requests.post(f"{SHIP_SERVICE_URL}/shipments/", json={
                "order_id": order.id,
                "address": shipping_address,
                "customer_name": customer_name,
                "phone": phone,
            }, timeout=5)
        except Exception:
            pass

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=201)

class OrderDetail(APIView):
    def get(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=404)
