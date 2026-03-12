from django.contrib import admin
from django.urls import path
from app.views import PaymentListCreate, PaymentDetail, PaymentByOrder

urlpatterns = [
    path('admin/', admin.site.urls),
    path('payments/', PaymentListCreate.as_view(), name='payment-list-create'),
    path('payments/<int:pk>/', PaymentDetail.as_view(), name='payment-detail'),
    path('payments/order/<int:order_id>/', PaymentByOrder.as_view(), name='payment-by-order'),
]
