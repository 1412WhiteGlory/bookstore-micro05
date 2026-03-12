from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import requests
import json

BOOK_SERVICE_URL = "http://book-service:8000"
CART_SERVICE_URL = "http://cart-service:8000"
COMMENT_RATE_SERVICE_URL = "http://comment-rate-service:8000"
ORDER_SERVICE_URL = "http://order-service:8000"
PAY_SERVICE_URL = "http://pay-service:8000"
SHIP_SERVICE_URL = "http://ship-service:8000"


def book_list(request):
    try:
        r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
        books = r.json()
    except Exception:
        books = []
    return render(request, "books.html", {"books": books})


def view_cart(request, customer_id):
    try:
        r = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/", timeout=5)
        items = r.json() if r.status_code == 200 else []
    except Exception:
        items = []

    try:
        books_r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
        books_map = {b['id']: b for b in books_r.json()}
    except Exception:
        books_map = {}

    enriched_items = []
    for item in items:
        book_info = books_map.get(item['book_id'], {})
        subtotal = float(book_info.get('price', 0)) * item['quantity']
        enriched_items.append({
            'id': item['id'],
            'book_id': item['book_id'],
            'title': book_info.get('title', f'Book #{item["book_id"]}'),
            'author': book_info.get('author', 'Unknown'),
            'price': book_info.get('price', 0),
            'quantity': item['quantity'],
            'subtotal': subtotal,
        })

    total = sum(i['subtotal'] for i in enriched_items)
    return render(request, "cart.html", {
        "items": enriched_items,
        "customer_id": customer_id,
        "total": total,
    })


@csrf_exempt
def api_add_to_cart(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Method not allowed"}, status=405)
    try:
        data = json.loads(request.body)
        r = requests.post(f"{CART_SERVICE_URL}/cart-items/", json=data, timeout=5)
        return JsonResponse(r.json(), status=r.status_code)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def api_cart_item(request, pk):
    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            r = requests.put(f"{CART_SERVICE_URL}/cart-items/{pk}/", json=data, timeout=5)
            return JsonResponse(r.json(), status=r.status_code)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    elif request.method == 'DELETE':
        try:
            r = requests.delete(f"{CART_SERVICE_URL}/cart-items/{pk}/", timeout=5)
            if r.status_code == 204:
                return JsonResponse({}, status=204)
            return JsonResponse(r.json(), status=r.status_code)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def api_clear_cart(request, customer_id):
    if request.method != 'DELETE':
        return JsonResponse({"error": "Method not allowed"}, status=405)
    try:
        r = requests.delete(f"{CART_SERVICE_URL}/carts/{customer_id}/clear/", timeout=5)
        if r.status_code in (200, 204):
            return JsonResponse({"message": "Cart cleared"}, status=200)
        return JsonResponse(r.json(), status=r.status_code)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def api_checkout(request):
    """Proxy checkout request to order-service (which calls pay + ship internally)."""
    if request.method != 'POST':
        return JsonResponse({"error": "Method not allowed"}, status=405)
    try:
        data = json.loads(request.body)
        r = requests.post(f"{ORDER_SERVICE_URL}/orders/", json=data, timeout=15)
        return JsonResponse(r.json(), status=r.status_code)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def checkout_success(request, order_id):
    """Render order confirmation page enriched with payment + shipment info."""
    try:
        order_resp = requests.get(f"{ORDER_SERVICE_URL}/orders/{order_id}/", timeout=5)
        order = order_resp.json() if order_resp.status_code == 200 else {}
    except Exception:
        order = {}

    try:
        pay_resp = requests.get(f"{PAY_SERVICE_URL}/payments/order/{order_id}/", timeout=5)
        payments = pay_resp.json() if pay_resp.status_code == 200 else []
        payment = payments[0] if payments else {}
    except Exception:
        payment = {}

    try:
        ship_resp = requests.get(f"{SHIP_SERVICE_URL}/shipments/order/{order_id}/", timeout=5)
        shipments = ship_resp.json() if ship_resp.status_code == 200 else []
        shipment = shipments[0] if shipments else {}
    except Exception:
        shipment = {}

    # Enrich order items with book titles
    items = order.get('items', [])
    try:
        books_r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
        books_map = {b['id']: b for b in books_r.json()}
    except Exception:
        books_map = {}

    enriched_items = []
    for item in items:
        book = books_map.get(item.get('book_id'), {})
        enriched_items.append({
            'book_id': item.get('book_id'),
            'title': book.get('title', f"Book #{item.get('book_id')}"),
            'author': book.get('author', 'Unknown'),
            'quantity': item.get('quantity'),
            'price': item.get('price'),
            'subtotal': float(item.get('price', 0)) * int(item.get('quantity', 0)),
        })

    return render(request, 'checkout_success.html', {
        'order': order,
        'payment': payment,
        'shipment': shipment,
        'items': enriched_items,
        'order_id': order_id,
    })


def system_docs(request):
    return render(request, 'docs.html')


# ─────────────────────────────────────────────────────
# ADMIN VIEWS
# ─────────────────────────────────────────────────────

def admin_dashboard(request):
    """Render admin dashboard – books + orders fetched server-side."""
    try:
        r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
        books = r.json() if r.status_code == 200 else []
    except Exception:
        books = []

    try:
        r = requests.get(f"{ORDER_SERVICE_URL}/orders/", timeout=5)
        orders_raw = r.json() if r.status_code == 200 else []
    except Exception:
        orders_raw = []

    # Enrich orders with book titles
    try:
        books_r  = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
        books_map = {b['id']: b for b in books_r.json()}
    except Exception:
        books_map = {}

    try:
        pay_r  = requests.get(f"{PAY_SERVICE_URL}/payments/", timeout=5)
        pays   = pay_r.json() if pay_r.status_code == 200 else []
        pay_map = {p['order_id']: p for p in pays}
    except Exception:
        pay_map = {}

    try:
        ship_r  = requests.get(f"{SHIP_SERVICE_URL}/shipments/", timeout=5)
        ships   = ship_r.json() if ship_r.status_code == 200 else []
        ship_map = {s['order_id']: s for s in ships}
    except Exception:
        ship_map = {}

    orders = []
    for o in orders_raw:
        enriched_items = []
        for item in o.get('items', []):
            bk = books_map.get(item.get('book_id'), {})
            unit_price = float(item.get('price', 0))
            quantity   = int(item.get('quantity', 1))
            enriched_items.append({
                **item,
                'title':      bk.get('title',  f"Book #{item.get('book_id')}"),
                'author':     bk.get('author', 'Unknown'),
                'unit_price': unit_price,
                'subtotal':   unit_price * quantity,
            })
        orders.append({
            **o,
            'items':   enriched_items,
            'payment': pay_map.get(o['id'], {}),
            'shipment': ship_map.get(o['id'], {}),
        })

    return render(request, 'admin_dashboard.html', {
        'books':  books,
        'orders': orders,
        'total_books':  len(books),
        'total_orders': len(orders),
        'total_revenue': sum(float(o.get('total_amount', 0)) for o in orders_raw),
    })


# ── Book CRUD proxy ────────────────────────────────────
@csrf_exempt
def api_admin_books(request):
    """GET list / POST create."""
    if request.method == 'GET':
        try:
            r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            return JsonResponse(r.json(), safe=False, status=r.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            r = requests.post(f"{BOOK_SERVICE_URL}/books/", json=data, timeout=5)
            return JsonResponse(r.json(), status=r.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def api_admin_book_detail(request, pk):
    """PUT update / DELETE delete a single book."""
    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            r = requests.put(f"{BOOK_SERVICE_URL}/books/{pk}/", json=data, timeout=5)
            return JsonResponse(r.json(), status=r.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    if request.method == 'DELETE':
        try:
            r = requests.delete(f"{BOOK_SERVICE_URL}/books/{pk}/", timeout=5)
            if r.status_code == 204:
                return JsonResponse({}, status=204)
            return JsonResponse(r.json(), status=r.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


# ─────────────────────────────────────────────────────
# REVIEW VIEWS
# ─────────────────────────────────────────────────────

def api_book_reviews(request, book_id):
    """GET all reviews + stats for a specific book."""
    try:
        reviews_r = requests.get(f"{COMMENT_RATE_SERVICE_URL}/reviews/book/{book_id}/", timeout=5)
        reviews = reviews_r.json() if reviews_r.status_code == 200 else []
    except Exception:
        reviews = []
    try:
        stats_r = requests.get(f"{COMMENT_RATE_SERVICE_URL}/books/{book_id}/stats/", timeout=5)
        stats = stats_r.json() if stats_r.status_code == 200 else {}
    except Exception:
        stats = {}
    return JsonResponse({"reviews": reviews, "stats": stats})


@csrf_exempt
def api_submit_review(request):
    """POST a review; if unique_together conflict, update the existing review."""
    if request.method != 'POST':
        return JsonResponse({"error": "Method not allowed"}, status=405)
    try:
        data = json.loads(request.body)
        r = requests.post(f"{COMMENT_RATE_SERVICE_URL}/reviews/", json=data, timeout=5)
        if r.status_code == 201:
            return JsonResponse(r.json(), status=201)
        # Unique-together conflict — find and update the existing review
        if r.status_code == 400:
            book_id = data.get('book_id')
            customer_id = data.get('customer_id')
            try:
                list_r = requests.get(
                    f"{COMMENT_RATE_SERVICE_URL}/reviews/book/{book_id}/", timeout=5
                )
                existing = [
                    rev for rev in list_r.json()
                    if rev.get('customer_id') == customer_id
                ]
                if existing:
                    pk = existing[0]['id']
                    upd = requests.put(
                        f"{COMMENT_RATE_SERVICE_URL}/reviews/{pk}/", json=data, timeout=5
                    )
                    return JsonResponse(upd.json(), status=upd.status_code)
            except Exception:
                pass
        return JsonResponse(r.json(), status=r.status_code)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
